from __future__ import annotations

import math

import numpy as np
import pytest
from hypothesis import given
from hypothesis import strategies as st
from hypothesis.extra.numpy import arrays

from lockframe.config import Waiver
from lockframe.score import (
    LookKey,
    apply_waivers,
    assign,
    combine,
    cosine,
    cosine_matrix,
    jump_flags,
    l2_normalize,
    off_model_flag,
    pairwise_similarities,
    severity,
    shot_score,
    threshold_from_similarities,
)

finite = st.floats(min_value=-100, max_value=100, allow_nan=False, allow_infinity=False)
vectors = arrays(np.float64, 8, elements=finite).filter(lambda v: np.linalg.norm(v) > 1e-3)


# --- similarity -------------------------------------------------------------


@given(vectors, vectors)
def test_cosine_is_symmetric_and_bounded(a: np.ndarray, b: np.ndarray) -> None:
    ab, ba = cosine(a, b), cosine(b, a)
    assert math.isclose(ab, ba, abs_tol=1e-9)
    assert -1.0 <= ab <= 1.0


@given(vectors)
def test_cosine_of_vector_with_itself_is_one(a: np.ndarray) -> None:
    assert math.isclose(cosine(a, a), 1.0, abs_tol=1e-9)


def test_cosine_rejects_zero_and_mismatched() -> None:
    with pytest.raises(ValueError, match="zero"):
        cosine([0, 0], [1, 0])
    with pytest.raises(ValueError, match="equal length"):
        cosine([1, 0], [1, 0, 0])


def test_cosine_matrix_shape_and_values() -> None:
    m = cosine_matrix([[1, 0], [0, 1]], [[1, 0], [1, 1], [0, 2]])
    assert m.shape == (2, 3)
    assert m[0, 0] == pytest.approx(1.0)
    assert m[1, 0] == pytest.approx(0.0)
    assert m[0, 1] == pytest.approx(1 / math.sqrt(2))


def test_l2_normalize_rows() -> None:
    out = l2_normalize([[3, 4], [0, 2]])
    assert np.allclose(np.linalg.norm(out, axis=1), 1.0)


def test_combine_rescales_missing_measures() -> None:
    weights = {"identity": 0.6, "dinov2": 0.4}
    assert combine({"identity": 0.9, "dinov2": 0.5}, weights) == pytest.approx(0.74)
    # A missing measure must not drag the score down.
    assert combine({"dinov2": 0.5}, weights) == pytest.approx(0.5)
    with pytest.raises(ValueError, match="no weighted measure"):
        combine({"face": 0.9}, weights)


# --- calibration ------------------------------------------------------------


def test_pairwise_similarities_counts_pairs() -> None:
    sims = pairwise_similarities(np.eye(4))
    assert len(sims) == 6
    assert all(s == pytest.approx(0.0) for s in sims)
    with pytest.raises(ValueError, match="at least two"):
        pairwise_similarities([[1.0, 0.0]])


def test_threshold_mean_minus_k_std() -> None:
    t = threshold_from_similarities([0.9, 0.8, 0.7], k=1.0, floor=0.1)
    assert t.mean == pytest.approx(0.8)
    assert t.value == pytest.approx(0.8 - np.std([0.9, 0.8, 0.7]))
    assert t.n_pairs == 3
    assert not t.floored


def test_threshold_respects_floor() -> None:
    t = threshold_from_similarities([0.6, 0.2], k=2.0, floor=0.5)
    assert t.value == 0.5
    assert t.floored


@given(st.lists(st.floats(-1, 1), min_size=1, max_size=20), st.floats(0, 5), st.floats(-1, 1))
def test_threshold_never_below_floor(sims: list[float], k: float, floor: float) -> None:
    assert threshold_from_similarities(sims, k, floor).value >= floor


# --- matching ---------------------------------------------------------------

MIRA = LookKey("mira", "default")
MIRA_WINTER = LookKey("mira", "winter")
KENJI = LookKey("kenji", "default")


def test_assign_picks_clear_winner() -> None:
    a = assign({MIRA: 0.9, KENJI: 0.5}, min_similarity=0.4, margin=0.05)
    assert a.assigned
    assert a.key == MIRA
    assert a.runner_up == 0.5


def test_assign_weak_match_is_unknown() -> None:
    a = assign({MIRA: 0.3}, min_similarity=0.4, margin=0.05)
    assert a.status == "unknown_weak"
    assert a.key is None


def test_assign_close_call_between_characters_is_unknown() -> None:
    a = assign({MIRA: 0.80, KENJI: 0.78}, min_similarity=0.4, margin=0.05)
    assert a.status == "unknown_ambiguous"


def test_assign_close_looks_of_same_character_is_fine() -> None:
    a = assign({MIRA: 0.80, MIRA_WINTER: 0.79, KENJI: 0.4}, min_similarity=0.4, margin=0.05)
    assert a.assigned
    assert a.key == MIRA


def test_assign_empty() -> None:
    assert assign({}, 0.4, 0.05).status == "unknown_empty"


# --- flags ------------------------------------------------------------------


def test_shot_score_is_median() -> None:
    assert shot_score([0.9, 0.2, 0.85]) == pytest.approx(0.85)
    with pytest.raises(ValueError, match="at least one"):
        shot_score([])


@pytest.mark.parametrize(
    ("margin", "expected"), [(0.0, "low"), (0.049, "low"), (0.05, "medium"), (0.2, "high")]
)
def test_severity_bands(margin: float, expected: str) -> None:
    assert severity(margin) == expected


def test_severity_rejects_negative() -> None:
    with pytest.raises(ValueError, match="negative"):
        severity(-0.1)


def test_off_model_flag() -> None:
    t = threshold_from_similarities([0.8], k=0, floor=0)
    assert off_model_flag(1, "mira", "default", 0.85, t) is None
    flag = off_model_flag(1, "mira", "default", 0.7, t)
    assert flag is not None
    assert flag.type == "off_model"
    assert flag.margin == pytest.approx(0.1)
    assert flag.severity == "medium"


def test_jump_flags_only_on_sharp_changes() -> None:
    appearances = [(0, [1.0, 0.0]), (2, [0.99, 0.05]), (5, [0.0, 1.0])]
    flags = jump_flags(appearances, "mira", "default", limit=0.15)
    assert [f.shot for f in flags] == [5]
    assert flags[0].type == "jump"
    assert flags[0].severity == "high"


def test_jump_flags_sorts_by_shot() -> None:
    flags = jump_flags([(5, [0.0, 1.0]), (0, [1.0, 0.0])], "mira", "default", limit=0.15)
    assert [f.shot for f in flags] == [5]


def test_waivers_mark_but_keep_flags() -> None:
    t = threshold_from_similarities([0.8], k=0, floor=0)
    f1 = off_model_flag(1, "mira", "default", 0.7, t)
    f2 = off_model_flag(2, "mira", "default", 0.7, t)
    assert f1 is not None
    assert f2 is not None
    waivers = [Waiver(shot=1, character="mira", reason="costume change is intended")]
    results = apply_waivers([f1, f2], waivers)
    assert [r.waived for r in results] == [True, False]
    assert results[0].reason == "costume change is intended"


def test_waiver_type_and_look_must_match_when_given() -> None:
    t = threshold_from_similarities([0.8], k=0, floor=0)
    flag = off_model_flag(1, "mira", "default", 0.7, t)
    assert flag is not None
    wrong_type = Waiver(shot=1, character="mira", type="jump", reason="only jumps")
    wrong_look = Waiver(shot=1, character="mira", look="winter", reason="other look")
    assert not apply_waivers([flag], [wrong_type, wrong_look])[0].waived


def test_input_errors_are_explicit() -> None:
    with pytest.raises(ValueError, match="at least one"):
        threshold_from_similarities([], k=1.0, floor=0.0)
    with pytest.raises(ValueError, match="k must be"):
        threshold_from_similarities([0.5], k=-1.0, floor=0.0)
    with pytest.raises(ValueError, match="matching widths"):
        cosine_matrix([[1, 0]], [[1, 0, 0]])
    with pytest.raises(ValueError, match="limit"):
        jump_flags([], "mira", "default", limit=0.0)
