"""Embedders (CCIP, DINOv2, SFace). ONNX implementations land in Milestone 2."""

from __future__ import annotations

from typing import Protocol

import numpy as np
from numpy.typing import NDArray

from lockframe.detect import Image


class Embedder(Protocol):
    model_id: str
    model_version: str

    def embed(self, crop: Image) -> NDArray[np.float32]: ...
