"""The character bible (lockframe.yaml) and the waivers file, validated with Pydantic.

Both files are user-edited, so every model forbids unknown keys: a typo such as
``smaple_frames`` fails loudly instead of being silently ignored.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any, Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

SLUG = r"^[a-z0-9][a-z0-9_-]*$"
HEX_COLOR = re.compile(r"^#[0-9A-Fa-f]{6}$")

FlagType = Literal["off_model", "jump", "color"]


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class Look(_Strict):
    """One appearance of a character: an outfit, hairstyle or age."""

    id: str = Field(pattern=SLUG)
    refs: list[Path] = Field(min_length=2, max_length=6)
    swatches: dict[str, str] = Field(default_factory=dict)

    @field_validator("swatches")
    @classmethod
    def _swatches_are_hex(cls, value: dict[str, str]) -> dict[str, str]:
        bad = {name: color for name, color in value.items() if not HEX_COLOR.match(color)}
        if bad:
            raise ValueError(f"swatches must be #RRGGBB colors, got {bad}")
        return value


class Character(_Strict):
    id: str = Field(pattern=SLUG)
    looks: list[Look] = Field(min_length=1)

    @model_validator(mode="after")
    def _unique_looks(self) -> Character:
        ids = [look.id for look in self.looks]
        if len(ids) != len(set(ids)):
            raise ValueError(f"character {self.id!r} has duplicate look ids: {ids}")
        return self


class Weights(_Strict):
    """How the per-measure similarities combine into one identity score."""

    identity: float = Field(default=0.6, ge=0.0, le=1.0)
    dinov2: float = Field(default=0.4, ge=0.0, le=1.0)

    @model_validator(mode="after")
    def _sum_to_one(self) -> Weights:
        if abs(self.identity + self.dinov2 - 1.0) > 1e-6:
            raise ValueError("weights must add up to 1.0")
        return self

    def as_dict(self) -> dict[str, float]:
        return {"identity": self.identity, "dinov2": self.dinov2}


class Calibration(_Strict):
    """Knobs for thresholds and flags. Defaults are placeholders until the M1 bench run."""

    k: float = Field(
        default=2.0, ge=0.0, description="Standard deviations below the reference mean"
    )
    floor: float = Field(default=0.5, ge=-1.0, le=1.0, description="Lowest threshold ever used")
    jump: float = Field(
        default=0.15, gt=0.0, le=2.0, description="Max cosine distance shot to shot"
    )
    min_similarity: float = Field(default=0.4, ge=-1.0, le=1.0)
    margin: float = Field(default=0.05, ge=0.0, le=2.0, description="Required lead over runner-up")


class Config(_Strict):
    project: str = Field(min_length=1)
    mode: Literal["anime", "live"] = "anime"
    sample_frames: int = Field(default=3, ge=1, le=12)
    seed: int = 0
    characters: list[Character] = Field(min_length=1)
    weights: Weights = Field(default_factory=Weights)
    calibration: Calibration = Field(default_factory=Calibration)
    explain: bool = False

    @model_validator(mode="after")
    def _unique_characters(self) -> Config:
        ids = [c.id for c in self.characters]
        if len(ids) != len(set(ids)):
            raise ValueError(f"duplicate character ids: {ids}")
        return self

    def missing_refs(self, base: Path) -> list[Path]:
        """Reference images that don't exist, resolved relative to the config's folder."""
        missing: list[Path] = []
        for character in self.characters:
            for look in character.looks:
                for ref in look.refs:
                    path = ref if ref.is_absolute() else base / ref
                    if not path.is_file():
                        missing.append(path)
        return missing


class Waiver(_Strict):
    """An intended change, such as a costume change, that should not fail the check."""

    shot: int = Field(ge=0)
    character: str = Field(pattern=SLUG)
    look: str | None = Field(default=None, pattern=SLUG)
    type: FlagType | None = None
    reason: str = Field(min_length=3)


class Waivers(_Strict):
    waivers: list[Waiver] = Field(default_factory=list)


def _read_yaml(path: Path) -> Any:
    with path.open(encoding="utf-8") as handle:
        return yaml.safe_load(handle)


def load_config(path: Path) -> Config:
    return Config.model_validate(_read_yaml(path))


def load_waivers(path: Path) -> Waivers:
    """A missing waivers file simply means no waivers."""
    if not path.exists():
        return Waivers()
    data = _read_yaml(path)
    return Waivers() if data is None else Waivers.model_validate(data)


EXAMPLE_CONFIG = """\
# Lockframe character bible. Paths are relative to this file.
project: my-project
mode: anime            # anime | live
sample_frames: 3
characters:
  - id: mira
    looks:
      - id: default
        refs: [bible/mira/front.png, bible/mira/side.png, bible/mira/back.png]
        swatches: {scarf: "#C0392B"}
      - id: winter
        refs: [bible/mira/winter-1.png, bible/mira/winter-2.png]
weights: {identity: 0.6, dinov2: 0.4}
explain: false         # optional Gemini notes on flagged shots, off by default
"""
