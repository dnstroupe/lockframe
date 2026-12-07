"""Pure scoring functions: arrays in, results out. No file or network access in this package."""

from lockframe.score.calibrate import Threshold, pairwise_similarities, threshold_from_similarities
from lockframe.score.flags import (
    Flag,
    FlagResult,
    apply_waivers,
    jump_flags,
    off_model_flag,
    severity,
    shot_score,
)
from lockframe.score.match import Assignment, LookKey, assign
from lockframe.score.similarity import combine, cosine, cosine_matrix, l2_normalize

__all__ = [
    "Assignment",
    "Flag",
    "FlagResult",
    "LookKey",
    "Threshold",
    "apply_waivers",
    "assign",
    "combine",
    "cosine",
    "cosine_matrix",
    "jump_flags",
    "l2_normalize",
    "off_model_flag",
    "pairwise_similarities",
    "severity",
    "shot_score",
    "threshold_from_similarities",
]
