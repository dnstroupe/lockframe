"""The report.json contract shared with the viewer.

``schema/report.schema.json`` is generated from these models (``scripts/export_schema.py``)
and the viewer's TypeScript types are generated from that file, so Python and TypeScript
cannot drift apart. CI fails if the committed schema is out of date.
"""

from __future__ import annotations

from collections.abc import Iterable
from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

REPORT_SCHEMA_VERSION: Literal["1.0"] = "1.0"

Verdict = Literal["pass", "fail", "pass_with_waivers"]


class _Model(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class ModelInfo(_Model):
    id: str
    version: str
    license: str


class Measures(_Model):
    identity: float | None = None
    dinov2: float | None = None
    color_delta_e: float | None = None


class ShotResult(_Model):
    shot: int = Field(ge=0)
    clip: str
    start_s: float = Field(ge=0)
    end_s: float = Field(ge=0)
    thumbnail: str | None = None
    scores: dict[str, float] = Field(
        default_factory=dict, description="Combined score per look, keyed 'character/look'"
    )
    thresholds: dict[str, float] = Field(default_factory=dict)
    not_checked: int = Field(default=0, ge=0, description="Crops skipped as too small or blurry")
    unknown: int = Field(default=0, ge=0, description="Crops not confidently matched to a look")


class ReportFlag(_Model):
    shot: int = Field(ge=0)
    character: str
    look: str
    type: Literal["off_model", "jump", "color"]
    severity: Literal["low", "medium", "high"]
    score: float
    threshold: float
    margin: float = Field(ge=0)
    measures: Measures = Field(default_factory=Measures)
    reference_image: str
    frame_crop: str
    waived: bool = False
    waiver_reason: str | None = None
    note: str | None = Field(
        default=None, description="Optional Gemini note. Never changes verdict."
    )


class Report(_Model):
    schema_version: Literal["1.0"] = REPORT_SCHEMA_VERSION
    lockframe_version: str
    project: str
    run_id: str
    created_at: datetime
    config_hash: str
    mode: Literal["anime", "live"]
    verdict: Verdict
    models: list[ModelInfo]
    looks: dict[str, list[str]] = Field(description="Reference image paths per 'character/look'")
    shots: list[ShotResult]
    flags: list[ReportFlag]


def verdict_for(flags: Iterable[ReportFlag]) -> Verdict:
    """Fail on any unwaived flag; pass with waivers if every flag was waived."""
    flag_list = list(flags)
    if any(not f.waived for f in flag_list):
        return "fail"
    return "pass_with_waivers" if flag_list else "pass"


def export_schema() -> dict[str, Any]:
    schema = Report.model_json_schema()
    schema["$schema"] = "https://json-schema.org/draft/2020-12/schema"
    schema["$id"] = "https://github.com/dnstroupe/lockframe/schema/report.schema.json"
    return schema
