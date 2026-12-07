from __future__ import annotations

from pathlib import Path

import pytest
import yaml
from pydantic import ValidationError

from lockframe.config import EXAMPLE_CONFIG, Config, load_config, load_waivers


def test_example_config_is_valid() -> None:
    cfg = Config.model_validate(yaml.safe_load(EXAMPLE_CONFIG))
    assert cfg.mode == "anime"
    assert [c.id for c in cfg.characters] == ["mira"]
    assert cfg.weights.as_dict() == {"identity": 0.6, "dinov2": 0.4}


def _base() -> dict[str, object]:
    return {
        "project": "p",
        "characters": [{"id": "mira", "looks": [{"id": "default", "refs": ["a.png", "b.png"]}]}],
    }


def test_unknown_keys_are_rejected() -> None:
    data = _base() | {"smaple_frames": 3}
    with pytest.raises(ValidationError, match="smaple_frames"):
        Config.model_validate(data)


def test_look_needs_two_to_six_refs() -> None:
    data = _base()
    data["characters"] = [{"id": "mira", "looks": [{"id": "default", "refs": ["a.png"]}]}]
    with pytest.raises(ValidationError):
        Config.model_validate(data)


def test_duplicate_ids_are_rejected() -> None:
    char = {"id": "mira", "looks": [{"id": "default", "refs": ["a.png", "b.png"]}]}
    with pytest.raises(ValidationError, match="duplicate character"):
        Config.model_validate({"project": "p", "characters": [char, char]})
    look = {"id": "default", "refs": ["a.png", "b.png"]}
    with pytest.raises(ValidationError, match="duplicate look"):
        Config.model_validate({"project": "p", "characters": [{"id": "m", "looks": [look, look]}]})


def test_weights_must_sum_to_one() -> None:
    data = _base() | {"weights": {"identity": 0.5, "dinov2": 0.4}}
    with pytest.raises(ValidationError, match=r"add up to 1\.0"):
        Config.model_validate(data)


def test_swatches_must_be_hex() -> None:
    data = _base()
    data["characters"] = [
        {"id": "m", "looks": [{"id": "d", "refs": ["a", "b"], "swatches": {"scarf": "red"}}]}
    ]
    with pytest.raises(ValidationError, match="#RRGGBB"):
        Config.model_validate(data)


def test_missing_refs_resolved_from_config_folder(tmp_path: Path) -> None:
    (tmp_path / "a.png").write_bytes(b"x")
    cfg = Config.model_validate(_base())
    assert cfg.missing_refs(tmp_path) == [tmp_path / "b.png"]


def test_load_config_and_waivers(tmp_path: Path) -> None:
    path = tmp_path / "lockframe.yaml"
    path.write_text(EXAMPLE_CONFIG, encoding="utf-8")
    assert load_config(path).project == "my-project"

    assert load_waivers(tmp_path / "missing.yaml").waivers == []
    empty = tmp_path / "empty.yaml"
    empty.write_text("", encoding="utf-8")
    assert load_waivers(empty).waivers == []

    waivers = tmp_path / "w.yaml"
    waivers.write_text(
        "waivers:\n  - {shot: 4, character: mira, look: winter, reason: costume change}\n",
        encoding="utf-8",
    )
    loaded = load_waivers(waivers).waivers
    assert loaded[0].shot == 4
    assert loaded[0].look == "winter"
