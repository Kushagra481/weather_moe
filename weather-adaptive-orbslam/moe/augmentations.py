from typing import Iterable

import cv2
import numpy as np

CONDITION_TO_EXPERT = {
    "clean": (0,),
    "rain": (1,),
    "snow": (1,),
    "fog": (2,),
    "low_light": (3,),
    "motion_blur": (4,),
    "rain_low_light": (1, 3),
}


def _rng(seed: int) -> np.random.Generator:
    return np.random.default_rng(seed)


def degrade(gray: np.ndarray, condition: str, seed: int) -> np.ndarray:
    """Deterministic image-only weather perturbations; depth/poses are not changed."""
    if gray.ndim != 2:
        raise ValueError("Weather augmentation expects a single-channel grayscale image")
    out = gray.astype(np.float32) / 255.0
    rng = _rng(seed)

    if condition in ("rain", "rain_low_light"):
        h, w = gray.shape
        streaks = np.zeros((h, w), np.float32)
        count = max(1, int(w * h / 600))
        xs = rng.integers(0, w, size=count)
        ys = rng.integers(0, h, size=count)
        lengths = rng.integers(5, 18, size=count)
        for x, y, length in zip(xs, ys, lengths):
            cv2.line(streaks, (int(x), int(y)), (int(x - 3), int(y + length)), 1.0, 1)
        streaks = cv2.GaussianBlur(streaks, (3, 3), 0.7)
        out = np.clip(out + 0.26 * streaks, 0.0, 1.0)

    if condition == "snow":
        h, w = gray.shape
        flakes = np.zeros((h, w), np.float32)
        count = max(1, int(w * h / 900))
        xs = rng.integers(0, w, size=count)
        ys = rng.integers(0, h, size=count)
        radii = rng.integers(1, 4, size=count)
        for x, y, radius in zip(xs, ys, radii):
            cv2.circle(flakes, (int(x), int(y)), int(radius), 1.0, -1)
        flakes = cv2.GaussianBlur(flakes, (3, 3), 0.8)
        out = np.clip(out * 0.86 + flakes * 0.38, 0.0, 1.0)

    if condition == "fog":
        h, w = gray.shape
        noise = rng.normal(0.0, 1.0, (max(2, h // 32), max(2, w // 32))).astype(np.float32)
        veil = cv2.resize(noise, (w, h), interpolation=cv2.INTER_CUBIC)
        veil = (veil - veil.min()) / max(float(veil.max() - veil.min()), 1e-6)
        veil = 0.7 + 0.3 * veil
        out = np.clip(out * (1.0 - 0.42) + (210.0 / 255.0) * 0.42 * veil, 0.0, 1.0)

    if condition in ("low_light", "rain_low_light"):
        gamma = 2.0
        out = np.power(np.clip(out, 0.0, 1.0), gamma)
        noise = rng.normal(0.0, 12.0 / 255.0, out.shape).astype(np.float32)
        out = np.clip(out + noise, 0.0, 1.0)

    if condition == "motion_blur":
        kernel = np.zeros((9, 9), np.float32)
        cv2.line(kernel, (0, 0), (8, 8), 1.0, 1)
        kernel /= kernel.sum()
        out = cv2.filter2D(out, -1, kernel)

    if condition not in CONDITION_TO_EXPERT:
        raise ValueError(f"Unknown condition {condition!r}; choose from {', '.join(CONDITION_TO_EXPERT)}")
    return np.round(np.clip(out, 0.0, 1.0) * 255.0).astype(np.uint8)


def condition_ids(condition: str) -> tuple[int, ...]:
    return CONDITION_TO_EXPERT[condition]


def iter_conditions(conditions: Iterable[str]):
    for condition in conditions:
        if condition not in CONDITION_TO_EXPERT:
            raise ValueError(f"Unknown condition {condition!r}")
        yield condition
