"""Build the sample report the viewer and its tests use. The data is invented for the demo."""

from __future__ import annotations

import json
import sys
from datetime import UTC, datetime
from pathlib import Path

from lockframe.report import ModelInfo, Report, ReportFlag, ShotResult, verdict_for
from lockframe.report.schema import Measures

TARGET = Path(__file__).resolve().parents[1] / "viewer" / "public" / "sample-report.json"


def build() -> Report:
    looks = {
        "mira/default": ["bible/mira/front.png", "bible/mira/side.png", "bible/mira/back.png"],
        "mira/winter": ["bible/mira/winter-1.png", "bible/mira/winter-2.png"],
        "kenji/default": ["bible/kenji/front.png", "bible/kenji/side.png"],
    }
    shots = [
        ShotResult(
            shot=0,
            clip="clips/01.mp4",
            start_s=0.0,
            end_s=3.2,
            scores={"mira/default": 0.91, "kenji/default": 0.88},
            thresholds={"mira/default": 0.78, "kenji/default": 0.74},
        ),
        ShotResult(
            shot=1,
            clip="clips/01.mp4",
            start_s=3.2,
            end_s=6.0,
            scores={"mira/default": 0.71},
            thresholds={"mira/default": 0.78},
        ),
        ShotResult(
            shot=2,
            clip="clips/02.mp4",
            start_s=0.0,
            end_s=4.5,
            scores={"mira/winter": 0.86, "kenji/default": 0.62},
            thresholds={"mira/winter": 0.80, "kenji/default": 0.74},
            not_checked=1,
        ),
        ShotResult(
            shot=3,
            clip="clips/02.mp4",
            start_s=4.5,
            end_s=7.0,
            scores={"kenji/default": 0.83},
            thresholds={"kenji/default": 0.74},
            unknown=1,
        ),
    ]
    flags = [
        ReportFlag(
            shot=1,
            character="mira",
            look="default",
            type="off_model",
            severity="medium",
            score=0.71,
            threshold=0.78,
            margin=0.07,
            measures=Measures(identity=0.69, dinov2=0.74),
            reference_image="bible/mira/front.png",
            frame_crop="crops/s1-mira.png",
            note="Outfit: scarf color shifted from red to maroon.",
        ),
        ReportFlag(
            shot=2,
            character="kenji",
            look="default",
            type="off_model",
            severity="high",
            score=0.62,
            threshold=0.74,
            margin=0.12,
            measures=Measures(identity=0.58, dinov2=0.68),
            reference_image="bible/kenji/front.png",
            frame_crop="crops/s2-kenji.png",
        ),
        ReportFlag(
            shot=2,
            character="mira",
            look="winter",
            type="jump",
            severity="low",
            score=0.82,
            threshold=0.85,
            margin=0.03,
            reference_image="bible/mira/winter-1.png",
            frame_crop="crops/s2-mira.png",
            waived=True,
            waiver_reason="Costume change into winter coat is intended.",
        ),
    ]
    return Report(
        lockframe_version="0.1.0.dev0",
        project="sample-project",
        run_id="sample-0001",
        created_at=datetime(2026, 12, 6, 12, 0, tzinfo=UTC),
        config_hash="0" * 64,
        mode="anime",
        verdict=verdict_for(flags),
        models=[
            ModelInfo(id="ccip", version="ccip-caformer-24-randaug-pruned", license="OpenRAIL"),
            ModelInfo(id="dinov2-base", version="facebook/dinov2-base", license="Apache-2.0"),
        ],
        looks=looks,
        shots=shots,
        flags=flags,
    )


def main(argv: list[str]) -> int:
    text = json.dumps(build().model_dump(mode="json"), indent=2) + "\n"
    if "--check" in argv:
        if not TARGET.exists() or TARGET.read_text("utf-8") != text:
            print(f"{TARGET} is out of date. Run: uv run python scripts/make_sample_report.py")
            return 1
        print("Sample report is up to date.")
        return 0
    TARGET.parent.mkdir(parents=True, exist_ok=True)
    TARGET.write_text(text, encoding="utf-8")
    print(f"Wrote {TARGET}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
