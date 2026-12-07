# Lockframe

**Measured continuity checks for AI-generated video.** Lockframe checks whether every character still matches their reference images from shot to shot, flags the shots that drifted, and shows the evidence side by side.

[![CI](https://github.com/dnstroupe/lockframe/actions/workflows/ci.yml/badge.svg)](https://github.com/dnstroupe/lockframe/actions/workflows/ci.yml)
![Status: pre-alpha](https://img.shields.io/badge/status-pre--alpha-orange)
![License: Apache 2.0](https://img.shields.io/badge/license-Apache%202.0-blue)

> **Status: pre-alpha.** The config format, scoring core, report schema and report viewer are built and tested. The video pipeline (shot detection, character detection and embeddings) arrives in Milestone 2. See the [roadmap](#roadmap).

## Why

AI video generators make each clip separately, so a character's face, hair, outfit and props can shift between shots. Today you catch that by scrubbing through every clip by eye. The tools that do check for it ask an AI model for an opinion, which you can't calibrate or test.

Lockframe measures instead:

- **Scores decide pass or fail.** Every flag shows its score, its threshold and the frames behind it.
- **Works on clips from any generator,** because it checks the output, not the prompt.
- **Built for anime as well as live action,** using [CCIP](https://huggingface.co/deepghs/ccip), a model trained to tell anime characters apart.
- **Runs on your computer.** Frames never leave your machine unless you turn on optional AI notes.
- **Fits into CI.** Exit codes and a GitHub Action let you block a render or a pull request on drift.

## How it works

```text
clips ─▶ split shots ─▶ find characters ─▶ embed ─▶ score vs bible ─▶ flag drift ─▶ report
                                                                          │
                                         optional: Gemini notes on flags ◀┘ (never changes the verdict)
```

1. You describe each character in `lockframe.yaml` with 2 to 6 reference images per look.
2. Lockframe samples frames from every shot, crops each character, and scores the crops against the bible.
3. Each look gets its own threshold, learned from how much its reference images vary.
4. Shots that fall below the threshold, or jump sharply from the previous shot, are flagged.
5. Intended changes, like a costume change, are waived in `lockframe.waivers.yaml` and stay visible in the report.

Details: [docs/scoring.md](docs/scoring.md) · Decisions: [docs/adr](docs/adr)

## Try it

The pipeline isn't released yet, but the config tools work today:

```bash
git clone https://github.com/dnstroupe/lockframe && cd lockframe
uv sync
uv run lockframe init          # writes an example lockframe.yaml
uv run lockframe validate      # checks the config and that every reference image exists
uv run lockframe doctor        # lists models, licenses and pin status
```

View the sample report:

```bash
cd viewer && npm ci && npm run dev
```

## Exit codes

| Code | Meaning |
| --- | --- |
| 0 | Pass: no unwaived flags |
| 1 | Drift found |
| 2 | Setup or input error |

## Models and licenses

| Model | Used for | License |
| --- | --- | --- |
| [CCIP](https://huggingface.co/deepghs/ccip) | Anime character identity | OpenRAIL (has use restrictions) |
| [DINOv2](https://huggingface.co/facebook/dinov2-base) | General appearance | Apache 2.0 |
| [DeepGHS anime face detection](https://huggingface.co/deepghs/anime_face_detection) | Anime faces | MIT |
| OpenCV YuNet and SFace | Real-person faces | Apache 2.0 |
| [PySceneDetect](https://www.scenedetect.com/) | Shot cuts | BSD 3-Clause |

InsightFace is deliberately not used: its pretrained models are licensed for non-commercial research only. Every model is pinned by SHA-256 in [`models.toml`](src/lockframe/models/models.toml) and won't load if the file doesn't match.

## Privacy

Everything runs locally. The only network calls are the one-time model download and, if you pass `--explain`, the reference image and flagged crop for each flag sent to the Gemini API. No file names or project details are sent.

## Roadmap

| Milestone | Scope | Status |
| --- | --- | --- |
| M1: Feasibility and first test set | Lockframe Bench v0, measure how well each model separates characters per style, pin model hashes | In progress |
| M2: Core checker | Shot detection, detectors, ONNX embedders, calibration, cache, `lockframe check` end to end | Planned |
| M3: Report viewer and notes | Compare drawer, keyboard controls, all states, optional Gemini notes | Planned (viewer basics done) |
| M4: CI integration and launch | GitHub Action, PyPI release, hosted demo, published benchmark results | Planned |

## Lockframe Bench

An open test set of original characters and clips made for this project, with planted errors and hand labels. See [bench/README.md](bench/README.md).

## Repository layout

```text
src/lockframe/     Python package: config, scoring, models, cache, report schema, CLI
viewer/            Static React report viewer (opens from disk, no server)
schema/            report.schema.json, shared by Python and TypeScript
action/            GitHub Action
bench/             Lockframe Bench test set and eval
docs/              Scoring explained, architecture decision records
```

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

Code: [Apache 2.0](LICENSE). Lockframe Bench data: CC BY 4.0 (once published).
