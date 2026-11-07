from pathlib import Path
from typing import Sequence

import cv2
import numpy as np
import torch
from torch.utils.data import Dataset

from .augmentations import CONDITION_TO_EXPERT, condition_ids, degrade


def load_associations(path: Path) -> list[tuple[float, str, str]]:
    rows = []
    with path.open(encoding="utf-8") as stream:
        for line_number, raw in enumerate(stream, 1):
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            columns = line.split()
            if len(columns) != 4:
                raise ValueError(f"{path}:{line_number}: expected 4 association fields")
            rows.append((float(columns[0]), columns[1], columns[3]))
    if not rows:
        raise ValueError(f"No RGB-D associations found in {path}")
    return rows


def frame_ranges(frame_count: int, train_end: float = 0.70, validation_end: float = 0.85):
    """Chronological splits prevent neighboring video frames crossing split boundaries."""
    if not 0.0 < train_end < validation_end < 1.0:
        raise ValueError("Expected 0 < train_end < validation_end < 1")
    train_stop = int(frame_count * train_end)
    validation_stop = int(frame_count * validation_end)
    return {
        "train": (0, train_stop),
        "validation": (train_stop, validation_stop),
        "test": (validation_stop, frame_count),
    }


def repeatability_target(clean: np.ndarray, degraded: np.ndarray, out_hw: tuple[int, int]):
    """Match real ORB detections and rasterize repeatable degraded keypoints."""
    orb = cv2.ORB_create(nfeatures=1400, scaleFactor=1.2, nlevels=8, edgeThreshold=19)
    clean_keypoints, clean_descriptors = orb.detectAndCompute(clean, None)
    degraded_keypoints, degraded_descriptors = orb.detectAndCompute(degraded, None)
    height, width = degraded.shape
    target = np.zeros((height, width), dtype=np.float32)

    if clean_descriptors is not None and degraded_descriptors is not None:
        matcher = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)
        matches = sorted(
            matcher.match(clean_descriptors, degraded_descriptors),
            key=lambda match: match.distance,
        )
        for match in matches:
            if match.distance > 72:
                continue
            clean_pt = np.asarray(clean_keypoints[match.queryIdx].pt)
            degraded_pt = np.asarray(degraded_keypoints[match.trainIdx].pt)
            if float(np.linalg.norm(clean_pt - degraded_pt)) > 8.0:
                continue
            x, y = np.rint(degraded_pt).astype(int)
            if 0 <= x < width and 0 <= y < height:
                cv2.circle(target, (int(x), int(y)), 5, 1.0, -1, lineType=cv2.LINE_AA)

    target = cv2.resize(target, (out_hw[1], out_hw[0]), interpolation=cv2.INTER_AREA)
    return np.clip(target, 0.0, 1.0).astype(np.float32)


class WeatherPairDataset(Dataset):
    def __init__(
        self,
        sequence_root: Path,
        split: str,
        conditions: Sequence[str],
        image_size: tuple[int, int] = (240, 320),
        seed: int = 2026,
        max_frames: int = 0,
        train_end: float = 0.70,
        validation_end: float = 0.85,
        augmentation_parameters=None,
    ):
        self.sequence_root = Path(sequence_root)
        self.rows = load_associations(self.sequence_root / "association.txt")
        ranges = frame_ranges(len(self.rows), train_end, validation_end)
        if split not in ranges:
            raise ValueError(f"split must be one of {', '.join(ranges)}")
        start, stop = ranges[split]
        frame_indices = list(range(start, stop))
        if max_frames > 0:
            frame_indices = frame_indices[:max_frames]
        self.conditions = tuple(conditions)
        if not self.conditions or any(c not in CONDITION_TO_EXPERT for c in self.conditions):
            raise ValueError("conditions must be non-empty known degradation labels")
        self.image_size = image_size
        self.seed = seed
        self.augmentation_parameters = augmentation_parameters or {}
        self.pairs = [(idx, condition) for idx in frame_indices for condition in self.conditions]

    def __len__(self):
        return len(self.pairs)

    def __getitem__(self, item):
        frame_index, condition = self.pairs[item]
        timestamp, rgb_relative, _ = self.rows[frame_index]
        rgb_path = self.sequence_root / rgb_relative
        color = cv2.imread(str(rgb_path), cv2.IMREAD_COLOR)
        if color is None:
            raise FileNotFoundError(f"Unable to decode RGB frame: {rgb_path}")
        clean = cv2.cvtColor(color, cv2.COLOR_BGR2GRAY)
        width, height = self.image_size[1], self.image_size[0]
        condition_seed = self.seed + frame_index * 1009 + sum(map(ord, condition))
        observed = degrade(clean, condition, condition_seed, self.augmentation_parameters)
        clean = cv2.resize(clean, (width, height), interpolation=cv2.INTER_AREA)
        observed = cv2.resize(observed, (width, height), interpolation=cv2.INTER_AREA)
        target = repeatability_target(clean, observed, (height // 8, width // 8))

        image_tensor = torch.from_numpy(observed.astype(np.float32)[None, ...] / 255.0)
        target_tensor = torch.from_numpy(target[None, ...])
        label = torch.zeros(5, dtype=torch.float32)
        for expert_id in condition_ids(condition):
            label[expert_id] = 1.0
        return {
            "image": image_tensor,
            "target": target_tensor,
            "labels": label,
            "condition": condition,
            "timestamp": timestamp,
        }
