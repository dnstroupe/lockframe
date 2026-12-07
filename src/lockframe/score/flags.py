"""Turn scores into flags, and apply the user's waivers."""

from __future__ import annotations

from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from itertools import pairwise
from statistics import median
from typing import Literal

from numpy.typing import ArrayLike

from lockframe.config import FlagType, Waiver
from lockframe.score.calibrate import Threshold
from lockframe.score.similarity import cosine

Severity = Literal["low", "medium", "high"]

# How far past the line a score falls before a flag counts as medium or high.
MEDIUM_AT = 0.05
HIGH_AT = 0.15


@dataclass(frozen=True)
class Flag:
    shot: int
    character: str
    look: str
    type: FlagType
    severity: Severity
    score: float
    threshold: float
    margin: float


@dataclass(frozen=True)
class FlagResult:
    flag: Flag
    waived: bool
    reason: str | None = None


def shot_score(frame_scores: Sequence[float]) -> float:
    """A shot's score is the median of its frames, so one blurry frame can't fail a shot."""
    if not frame_scores:
        raise ValueError("a shot needs at least one scored frame")
    return float(median(frame_scores))


def severity(margin: float) -> Severity:
    if margin < 0:
        raise ValueError("margin is a distance past the line and can't be negative")
    if margin >= HIGH_AT:
        return "high"
    if margin >= MEDIUM_AT:
        return "medium"
    return "low"


def off_model_flag(
    shot: int, character: str, look: str, score: float, threshold: Threshold
) -> Flag | None:
    """Flag a shot whose score for a look falls below that look's threshold."""
    if score >= threshold.value:
        return None
    margin = threshold.value - score
    return Flag(
        shot=shot,
        character=character,
        look=look,
        type="off_model",
        severity=severity(margin),
        score=score,
        threshold=threshold.value,
        margin=margin,
    )


def jump_flags(
    appearances: Sequence[tuple[int, ArrayLike]], character: str, look: str, limit: float
) -> list[Flag]:
    """Flag sharp changes between consecutive appearances of the same look.

    ``appearances`` is (shot index, mean embedding) in timeline order. Distance is
    1 - cosine similarity. This catches drift that stays above the bible threshold but
    jumps visibly from one shot to the next.
    """
    if limit <= 0:
        raise ValueError("limit must be > 0")
    ordered = sorted(appearances, key=lambda item: item[0])
    flags: list[Flag] = []
    for (_, prev), (shot, current) in pairwise(ordered):
        similarity = cosine(prev, current)
        distance = 1.0 - similarity
        if distance > limit:
            margin = distance - limit
            flags.append(
                Flag(
                    shot=shot,
                    character=character,
                    look=look,
                    type="jump",
                    severity=severity(margin),
                    score=similarity,
                    threshold=1.0 - limit,
                    margin=margin,
                )
            )
    return flags


def _matches(waiver: Waiver, flag: Flag) -> bool:
    return (
        waiver.shot == flag.shot
        and waiver.character == flag.character
        and (waiver.look is None or waiver.look == flag.look)
        and (waiver.type is None or waiver.type == flag.type)
    )


def apply_waivers(flags: Iterable[Flag], waivers: Sequence[Waiver]) -> list[FlagResult]:
    """Mark flags covered by a waiver. Waived flags stay in the results, never deleted."""
    results: list[FlagResult] = []
    for flag in flags:
        match = next((w for w in waivers if _matches(w, flag)), None)
        results.append(
            FlagResult(flag=flag, waived=match is not None, reason=match.reason if match else None)
        )
    return results
