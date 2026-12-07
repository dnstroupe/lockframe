"""Character detection. Implementations (anime faces and heads, YuNet) land in Milestone 2."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

import numpy as np
from numpy.typing import NDArray

Image = NDArray[np.uint8]


@dataclass(frozen=True)
class Box:
    x: int
    y: int
    w: int
    h: int
    score: float
    label: str

    @property
    def area(self) -> int:
        return self.w * self.h


class Detector(Protocol):
    model_id: str

    def detect(self, image: Image) -> list[Box]: ...


def iou(a: Box, b: Box) -> float:
    """Intersection over union, used to skip heavily overlapping character crops."""
    x1, y1 = max(a.x, b.x), max(a.y, b.y)
    x2, y2 = min(a.x + a.w, b.x + b.w), min(a.y + a.h, b.y + b.h)
    inter = max(0, x2 - x1) * max(0, y2 - y1)
    union = a.area + b.area - inter
    return 0.0 if union == 0 else inter / union


def big_enough(box: Box, image_shape: tuple[int, ...], min_fraction: float = 0.02) -> bool:
    """Crops smaller than this share of the frame are reported as 'not checked'."""
    height, width = image_shape[0], image_shape[1]
    return box.area >= min_fraction * width * height
