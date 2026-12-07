"""Decide which character look a crop belongs to, or say honestly that we don't know."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Literal, NamedTuple


class LookKey(NamedTuple):
    character: str
    look: str


@dataclass(frozen=True)
class Assignment:
    key: LookKey | None
    score: float | None
    runner_up: float | None
    status: Literal["assigned", "unknown_weak", "unknown_ambiguous", "unknown_empty"]

    @property
    def assigned(self) -> bool:
        return self.status == "assigned"


def assign(scores: Mapping[LookKey, float], min_similarity: float, margin: float) -> Assignment:
    """Assign a crop to its best-matching look.

    The crop is "unknown" when the best score is too low, or when the best and second-best
    belong to *different* characters and are too close to call. Two looks of the same
    character being close is fine: the character is certain, and the best look wins.
    """
    if not scores:
        return Assignment(key=None, score=None, runner_up=None, status="unknown_empty")

    ranked = sorted(scores.items(), key=lambda item: item[1], reverse=True)
    best_key, best = ranked[0]
    rival = next((s for k, s in ranked[1:] if k.character != best_key.character), None)

    if best < min_similarity:
        return Assignment(key=None, score=best, runner_up=rival, status="unknown_weak")
    if rival is not None and best - rival < margin:
        return Assignment(key=None, score=best, runner_up=rival, status="unknown_ambiguous")
    return Assignment(key=best_key, score=best, runner_up=rival, status="assigned")
