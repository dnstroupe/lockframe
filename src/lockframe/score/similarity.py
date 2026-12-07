"""Vector similarity helpers shared by every measure."""

from __future__ import annotations

from collections.abc import Mapping

import numpy as np
from numpy.typing import ArrayLike, NDArray

FloatArray = NDArray[np.float64]


def l2_normalize(x: ArrayLike) -> FloatArray:
    """Scale each row (or a single vector) to unit length. Zero vectors are an error."""
    arr = np.asarray(x, dtype=np.float64)
    norms = np.linalg.norm(arr, axis=-1, keepdims=True)
    if np.any(norms == 0):
        raise ValueError("cannot normalize a zero vector")
    result: FloatArray = arr / norms
    return result


def cosine(a: ArrayLike, b: ArrayLike) -> float:
    """Cosine similarity of two 1-D vectors, clipped to [-1, 1] against rounding error."""
    va, vb = l2_normalize(a), l2_normalize(b)
    if va.ndim != 1 or vb.ndim != 1 or va.shape != vb.shape:
        raise ValueError(f"expected two vectors of equal length, got {va.shape} and {vb.shape}")
    return float(np.clip(va @ vb, -1.0, 1.0))


def cosine_matrix(a: ArrayLike, b: ArrayLike) -> FloatArray:
    """All pairwise cosine similarities between rows of ``a`` (n, d) and ``b`` (m, d)."""
    ma, mb = l2_normalize(a), l2_normalize(b)
    if ma.ndim != 2 or mb.ndim != 2 or ma.shape[1] != mb.shape[1]:
        raise ValueError(f"expected 2-D arrays with matching widths, got {ma.shape} and {mb.shape}")
    result: FloatArray = np.clip(ma @ mb.T, -1.0, 1.0)
    return result


def combine(scores: Mapping[str, float], weights: Mapping[str, float]) -> float:
    """Weighted mean over the measures that are present.

    A measure can be missing for a crop (no visible face, for example). The weights of the
    measures that are present are rescaled to add up to 1, so a missing measure never drags
    the score down.
    """
    present = {name: w for name, w in weights.items() if name in scores and w > 0}
    total = sum(present.values())
    if total == 0:
        raise ValueError("no weighted measure is present")
    return sum(scores[name] * w for name, w in present.items()) / total
