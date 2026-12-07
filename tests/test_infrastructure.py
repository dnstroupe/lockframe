"""Registry, cache, report schema, ingest helpers, detection helpers and notes."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pytest

from lockframe.cache import Cache
from lockframe.detect import Box, big_enough, iou
from lockframe.explain import note_input_hash, parse_note
from lockframe.ingest import Shot, sample_frames
from lockframe.models import (
    HashMismatchError,
    UnpinnedModelError,
    load_registry,
    sha256_file,
    verify,
)
from lockframe.report import Report, ReportFlag, export_schema, verdict_for

ROOT = Path(__file__).resolve().parents[1]

# --- registry ---------------------------------------------------------------


def test_packaged_registry_lists_expected_models() -> None:
    specs = load_registry()
    assert {s.id for s in specs} >= {"ccip", "dinov2-base", "anime-face", "yunet", "sface"}
    assert all(s.commercial_use for s in specs)
    assert not any("insightface" in s.url.lower() for s in specs)


def test_verify_pinned_and_unpinned(tmp_path: Path) -> None:
    model = tmp_path / "m.onnx"
    model.write_bytes(b"weights")
    digest = sha256_file(model)
    registry = tmp_path / "models.toml"
    registry.write_text(
        f"""
[[model]]
id = "good"
task = "t"
version = "1"
url = "https://example.com/m.onnx"
sha256 = "{digest}"
license = "MIT"
commercial_use = true

[[model]]
id = "unpinned"
task = "t"
version = "1"
url = "https://example.com/m.onnx"
sha256 = ""
license = "MIT"
commercial_use = true
""",
        encoding="utf-8",
    )
    good, unpinned = load_registry(registry)
    verify(good, model)
    with pytest.raises(UnpinnedModelError):
        verify(unpinned, model)
    model.write_bytes(b"tampered")
    with pytest.raises(HashMismatchError):
        verify(good, model)


def test_registry_rejects_bad_hash(tmp_path: Path) -> None:
    registry = tmp_path / "models.toml"
    registry.write_text(
        '[[model]]\nid="x"\ntask="t"\nversion="1"\nurl="u"\nsha256="abc"\n'
        'license="MIT"\ncommercial_use=true\n',
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="64 hex"):
        load_registry(registry)


# --- cache ------------------------------------------------------------------


def test_cache_round_trip_is_keyed_by_model_version(tmp_path: Path) -> None:
    with Cache(tmp_path / "cache.db") as cache:
        assert cache.schema_version == 1
        vec = np.arange(4, dtype=np.float32)
        cache.put_embedding("crop-1", "ccip", "v1", vec)
        got = cache.get_embedding("crop-1", "ccip", "v1")
        assert got is not None
        assert np.array_equal(got, vec)
        assert cache.get_embedding("crop-1", "ccip", "v2") is None
        with pytest.raises(ValueError, match="1-D"):
            cache.put_embedding("crop-2", "ccip", "v1", np.zeros((2, 2)))
        assert cache.get_note("h") is None
        cache.put_note("h", "note")
        assert cache.get_note("h") == "note"


# --- report schema ----------------------------------------------------------


def test_committed_schema_matches_models() -> None:
    committed = json.loads((ROOT / "schema" / "report.schema.json").read_text("utf-8"))
    assert committed == json.loads(json.dumps(export_schema(), sort_keys=True))


def test_sample_report_validates() -> None:
    raw = (ROOT / "viewer" / "public" / "sample-report.json").read_text("utf-8")
    report = Report.model_validate_json(raw)
    assert report.verdict == verdict_for(report.flags)


def _flag(waived: bool) -> ReportFlag:
    return ReportFlag(
        shot=0,
        character="m",
        look="d",
        type="off_model",
        severity="low",
        score=0.5,
        threshold=0.6,
        margin=0.1,
        reference_image="r.png",
        frame_crop="c.png",
        waived=waived,
    )


def test_verdict() -> None:
    assert verdict_for([]) == "pass"
    assert verdict_for([_flag(True)]) == "pass_with_waivers"
    assert verdict_for([_flag(True), _flag(False)]) == "fail"


# --- ingest and detect ------------------------------------------------------


def test_sample_frames_is_deterministic_and_in_range() -> None:
    shot = Shot(clip=Path("c.mp4"), index=0, start_frame=10, end_frame=40, fps=24.0)
    frames = sample_frames(shot, 3, seed=1)
    assert frames == [10, 25, 40]
    assert sample_frames(shot, 3, seed=1) == frames
    assert shot.start_s == pytest.approx(10 / 24)


def test_sample_frames_short_shot_returns_all() -> None:
    shot = Shot(clip=Path("c.mp4"), index=0, start_frame=0, end_frame=1, fps=24.0)
    assert sample_frames(shot, 5, seed=0) == [0, 1]
    with pytest.raises(ValueError, match="count"):
        sample_frames(shot, 0, seed=0)


def test_iou_and_size_filter() -> None:
    a = Box(0, 0, 10, 10, 0.9, "face")
    b = Box(5, 0, 10, 10, 0.9, "face")
    assert iou(a, a) == pytest.approx(1.0)
    assert iou(a, b) == pytest.approx(50 / 150)
    assert iou(a, Box(20, 20, 5, 5, 0.9, "face")) == 0.0
    assert big_enough(a, (100, 100, 3), min_fraction=0.01)
    assert not big_enough(a, (100, 100, 3), min_fraction=0.02)


# --- explain ----------------------------------------------------------------


def test_note_parsing_and_hash() -> None:
    good = parse_note(
        '{"category": "outfit", "summary": "Scarf turned maroon.", "confidence": "high"}'
    )
    assert good is not None
    assert good.category == "outfit"
    assert parse_note('{"category": "vibes", "summary": "x", "confidence": "high"}') is None
    assert parse_note("not json") is None
    h1 = note_input_hash("m", b"ref", b"crop", "off_model")
    assert h1 == note_input_hash("m", b"ref", b"crop", "off_model")
    assert h1 != note_input_hash("m", b"re", b"fcrop", "off_model")
