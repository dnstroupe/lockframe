"""Shot detection and frame sampling. Implementations land in Milestone 2."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

import numpy as np


@dataclass(frozen=True)
class Shot:
    clip: Path
    index: int
    start_frame: int
    end_frame: int
    fps: float

    @property
    def start_s(self) -> float:
        return self.start_frame / self.fps

    @property
    def end_s(self) -> float:
        return self.end_frame / self.fps


class ShotDetector(Protocol):
    def detect(self, clip: Path) -> list[Shot]: ...


def sample_frames(shot: Shot, count: int, seed: int) -> list[int]:
    """Pick ``count`` frame numbers in a shot: first, last, then evenly spaced, deterministic.

    The seed only breaks ties when a shot has fewer frames than requested, so the same
    config and seed always produce the same frames.
    """
    if count < 1:
        raise ValueError("count must be >= 1")
    length = shot.end_frame - shot.start_frame + 1
    if length <= 0:
        raise ValueError("shot has no frames")
    if count >= length:
        return list(range(shot.start_frame, shot.end_frame + 1))
    picks = np.linspace(shot.start_frame, shot.end_frame, num=count)
    frames = sorted({round(float(p)) for p in picks})
    rng = np.random.default_rng(seed)
    pool = [f for f in range(shot.start_frame, shot.end_frame + 1) if f not in frames]
    while len(frames) < count and pool:
        frames.append(pool.pop(int(rng.integers(len(pool)))))
    return sorted(frames)
