#!/usr/bin/env python3
"""Validate TUM RGB-D data, associate timestamps, and build fixed-seed variants."""
import argparse
import hashlib
import json
import shutil
import tarfile
import urllib.request
from pathlib import Path

import cv2
import numpy as np
import yaml

from moe.augmentations import degrade, iter_conditions
from moe.dataset import load_associations


def read_timestamp_list(path: Path) -> list[tuple[float, str]]:
    rows = []
    with path.open(encoding="utf-8") as stream:
        for line_number, raw in enumerate(stream, 1):
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            fields = line.split()
            if len(fields) < 2:
                raise ValueError(f"{path}:{line_number}: malformed timestamp row")
            rows.append((float(fields[0]), fields[1]))
    return sorted(rows)


def associate(rgb_rows, depth_rows, max_delta: float):
    candidates = sorted(
        (abs(rgb_t - depth_t), rgb_i, depth_i)
        for rgb_i, (rgb_t, _) in enumerate(rgb_rows)
        for depth_i, (depth_t, _) in enumerate(depth_rows)
        if abs(rgb_t - depth_t) <= max_delta
    )
    used_rgb, used_depth, pairs = set(), set(), []
    for _, rgb_i, depth_i in candidates:
        if rgb_i in used_rgb or depth_i in used_depth:
            continue
        used_rgb.add(rgb_i)
        used_depth.add(depth_i)
        rgb_t, rgb_path = rgb_rows[rgb_i]
        depth_t, depth_path = depth_rows[depth_i]
        pairs.append((rgb_t, rgb_path, depth_t, depth_path))
    return sorted(pairs)


def write_association(source: Path, max_delta: float) -> Path:
    association_path = source / "association.txt"
    rgb_path, depth_path = source / "rgb.txt", source / "depth.txt"
    if association_path.exists():
        rows = load_associations(association_path)
        for _, rgb_name, depth_name in rows:
            if not (source / rgb_name).is_file() or not (source / depth_name).is_file():
                raise FileNotFoundError(f"Missing associated RGB/depth file under {source}")
        return association_path
    rgb_rows, depth_rows = read_timestamp_list(rgb_path), read_timestamp_list(depth_path)
    pairs = associate(rgb_rows, depth_rows, max_delta)
    if not pairs:
        raise RuntimeError("No RGB/depth pairs satisfy the configured timestamp tolerance")
    with association_path.open("w", encoding="utf-8") as stream:
        stream.write("# rgb_timestamp rgb_path depth_timestamp depth_path\n")
        for rgb_t, rgb_name, depth_t, depth_name in pairs:
            stream.write(f"{rgb_t:.9f} {rgb_name} {depth_t:.9f} {depth_name}\n")
    return association_path


def copy_unchanged(source: Path, destination: Path):
    destination.parent.mkdir(parents=True, exist_ok=True)
    if destination.exists():
        if not source.samefile(destination):
            if hashlib.sha256(source.read_bytes()).digest() != hashlib.sha256(destination.read_bytes()).digest():
                raise FileExistsError(f"Existing output differs from original: {destination}; use a fresh output root")
        return
    try:
        destination.hardlink_to(source)
    except OSError:
        shutil.copy2(source, destination)


def validate_sequence(source: Path):
    rows = load_associations(source / "association.txt")
    previous = -float("inf")
    shapes = set()
    for timestamp, rgb_name, depth_name in rows:
        if timestamp <= previous:
            raise ValueError("Associated RGB timestamps must be strictly increasing")
        previous = timestamp
        rgb = cv2.imread(str(source / rgb_name), cv2.IMREAD_COLOR)
        depth = cv2.imread(str(source / depth_name), cv2.IMREAD_UNCHANGED)
        if rgb is None or depth is None:
            raise ValueError(f"Undecodable RGB/depth pair: {rgb_name}, {depth_name}")
        if depth.ndim != 2 or rgb.shape[:2] != depth.shape:
            raise ValueError(f"RGB/depth dimensions differ for {rgb_name}")
        if depth.dtype not in (np.dtype("uint16"), np.dtype("float32")):
            raise ValueError(f"Unsupported depth data type: {depth.dtype}")
        shapes.add(tuple(depth.shape))
    groundtruth = np.loadtxt(source / "groundtruth.txt")
    if groundtruth.ndim != 2 or groundtruth.shape[1] != 8 or len(groundtruth) < 3:
        raise ValueError("TUM groundtruth must have timestamp, xyz and xyzw quaternion columns")
    if not np.isfinite(groundtruth).all() or np.any(np.diff(groundtruth[:, 0]) <= 0):
        raise ValueError("Ground-truth values must be finite with increasing timestamps")
    norms = np.linalg.norm(groundtruth[:, 4:8], axis=1)
    if np.max(np.abs(norms - 1)) > 0.01:
        raise ValueError("Invalid ground-truth quaternion normalization")
    result = {
        "associated_rgbd_pairs": len(rows),
        "depth_shapes": [list(shape) for shape in sorted(shapes)],
        "groundtruth_poses": len(groundtruth),
        "groundtruth_sha256": hashlib.sha256((source / "groundtruth.txt").read_bytes()).hexdigest(),
    }
    result_path = Path("results/dataset_validation.json")
    result_path.parent.mkdir(parents=True, exist_ok=True)
    result_path.write_text(json.dumps(result, indent=2) + "\n")
    return result


def prepare(source: Path, output_root: Path, conditions, seed: int, max_delta: float, parameters=None):
    source = source.resolve()
    output_root = output_root.resolve()
    for required in ("rgb.txt", "depth.txt", "groundtruth.txt"):
        if not (source / required).is_file():
            raise FileNotFoundError(f"TUM sequence is missing {required}: {source / required}")
    association_path = write_association(source, max_delta)
    validate_sequence(source)
    pairs = load_associations(association_path)
    for condition in iter_conditions(conditions):
        destination = output_root / condition
        (destination / "rgb").mkdir(parents=True, exist_ok=True)
        (destination / "depth").mkdir(parents=True, exist_ok=True)
        for frame_index, (_, rgb_relative, depth_relative) in enumerate(pairs):
            rgb_source = source / rgb_relative
            depth_source = source / depth_relative
            rgb_destination = destination / rgb_relative
            depth_destination = destination / depth_relative
            image = cv2.imread(str(rgb_source), cv2.IMREAD_COLOR)
            if image is None:
                raise RuntimeError(f"Could not decode TUM RGB frame {rgb_source}")
            if condition == "clean":
                copy_unchanged(rgb_source, rgb_destination)
            else:
                rgb_destination.parent.mkdir(parents=True, exist_ok=True)
                degraded = degrade(
                    cv2.cvtColor(image, cv2.COLOR_BGR2GRAY),
                    condition,
                    seed + frame_index * 1009 + sum(map(ord, condition)),
                    parameters,
                )
                if not cv2.imwrite(str(rgb_destination), degraded):
                    raise IOError(f"Could not write generated RGB frame {rgb_destination}")
            copy_unchanged(depth_source, depth_destination)

        # Original camera poses and source metadata remain byte-identical.
        for filename in ("groundtruth.txt", "rgb.txt", "depth.txt"):
            shutil.copy2(source / filename, destination / filename)
        shutil.copy2(association_path, destination / "association.txt")

    return len(pairs)


def download_sequence(url: str, data_root: Path, sequence_name: str):
    data_root.mkdir(parents=True, exist_ok=True)
    archive = data_root / f"{sequence_name}.tgz"
    if not archive.exists():
        print(f"Downloading {url} to {archive}")
        urllib.request.urlretrieve(url, archive)
    # Extract only after validating all members stay below data_root.
    with tarfile.open(archive, "r:gz") as tar:
        base = data_root.resolve()
        for member in tar.getmembers():
            target = (data_root / member.name).resolve()
            if base not in target.parents and target != base:
                raise RuntimeError(f"Unsafe archive member path: {member.name}")
        tar.extractall(data_root, filter="data")
    extracted = data_root / sequence_name
    if not extracted.is_dir():
        candidates = list(data_root.glob("rgbd_dataset_freiburg1_xyz"))
        if candidates:
            extracted = candidates[0]
        else:
            raise FileNotFoundError(f"Archive did not contain expected sequence {sequence_name}")
    return extracted


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", type=Path, default=Path("configs/experiment.yaml"))
    parser.add_argument("--sequence-root", type=Path)
    parser.add_argument("--output-root", type=Path, default=Path("data/synthetic"))
    parser.add_argument("--download", action="store_true")
    parser.add_argument("--conditions", nargs="+")
    args = parser.parse_args()
    config = yaml.safe_load(args.config.read_text(encoding="utf-8"))
    dataset = config["dataset"]
    source = args.sequence_root or Path(dataset["root"])
    if args.download and not source.is_dir():
        source = download_sequence(
            dataset["download_url"], Path("data"), dataset["sequence"]
        )
    if not source.is_dir():
        parser.error(f"Dataset path does not exist: {source}; pass --sequence-root or --download")
    conditions = args.conditions or config["augmentation"]["conditions"]
    count = prepare(
        source,
        args.output_root,
        conditions,
        int(config["project"]["seed"]),
        float(dataset["association_max_delta"]),
        config["augmentation"],
    )
    print(f"Prepared {len(conditions)} condition(s) from {count} associated RGB-D frames.")
    print("Weather variants change RGB only; depth and ground-truth files are copied unchanged.")


if __name__ == "__main__":
    main()
