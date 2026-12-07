from __future__ import annotations

from pathlib import Path

from typer.testing import CliRunner

from lockframe import __version__
from lockframe.cli import Exit, app

runner = CliRunner()


def test_version() -> None:
    result = runner.invoke(app, ["version"])
    assert result.exit_code == 0
    assert result.output.strip() == __version__


def test_init_then_validate_reports_missing_refs(tmp_path: Path) -> None:
    config = tmp_path / "lockframe.yaml"
    assert runner.invoke(app, ["init", str(config)]).exit_code == 0
    assert runner.invoke(app, ["init", str(config)]).exit_code == Exit.ERROR

    result = runner.invoke(app, ["validate", "--config", str(config)])
    assert result.exit_code == Exit.ERROR
    assert "reference images are missing" in result.output

    for name in ["front", "side", "back", "winter-1", "winter-2"]:
        path = tmp_path / "bible" / "mira" / f"{name}.png"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b"png")
    result = runner.invoke(app, ["validate", "--config", str(config)])
    assert result.exit_code == 0, result.output
    assert "Config OK." in result.output


def test_validate_bad_and_missing_config(tmp_path: Path) -> None:
    assert runner.invoke(app, ["validate", "-c", str(tmp_path / "nope.yaml")]).exit_code == 2
    bad = tmp_path / "bad.yaml"
    bad.write_text("project: p\ncharacters: []\n", encoding="utf-8")
    result = runner.invoke(app, ["validate", "-c", str(bad)])
    assert result.exit_code == Exit.ERROR
    assert "invalid" in result.output


def test_doctor_lists_models() -> None:
    result = runner.invoke(app, ["doctor"])
    assert result.exit_code == 0
    assert "ccip" in result.output
    assert "OpenRAIL" in result.output


def test_check_is_not_ready_yet(tmp_path: Path) -> None:
    config = tmp_path / "lockframe.yaml"
    runner.invoke(app, ["init", str(config)])
    result = runner.invoke(app, ["check", str(tmp_path), "-c", str(config)])
    assert result.exit_code == Exit.ERROR
