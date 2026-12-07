"""Per-look thresholds learned from how much the reference images vary among themselves."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np
from numpy.typing import ArrayLike

from lockframe.score.similarity import cosine_matrix


@dataclass(frozen=True)
class Threshold:
    mean: float
    std: float
    value: float
    n_pairs: int
    floored: bool


def pairwise_similarities(embeddings: ArrayLike) -> list[float]:
    """Cosine similarity of every distinct pair of reference embeddings (upper triangle)."""
    arr = np.asarray(embeddings, dtype=np.float64)
    if arr.ndim != 2 or arr.shape[0] < 2:
        raise ValueError("need at least two reference embeddings")
    sims = cosine_matrix(arr, arr)
    rows, cols = np.triu_indices(arr.shape[0], k=1)
    return [float(s) for s in sims[rows, cols]]


def threshold_from_similarities(sims: Sequence[float], k: float, floor: float) -> Threshold:
    """Threshold = mean - k * std of the reference similarities, never below ``floor``.

    A character whose references are very consistent gets a tight threshold. One whose
    references vary a lot (different angles, lighting) gets a looser one, so it isn't
    flagged for ordinary variation.
    """
    if not sims:
        raise ValueError("need at least one reference similarity")
    if k < 0:
        raise ValueError("k must be >= 0")
    values = np.asarray(sims, dtype=np.float64)
    mean = float(values.mean())
    std = float(values.std())
    raw = mean - k * std
    return Threshold(
        mean=mean,
        std=std,
        value=max(floor, raw),
        n_pairs=len(values),
        floored=raw < floor,
    )
