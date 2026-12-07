# Lockframe Bench

An open test set for character continuity in AI-generated video. Everything here is made new for this project and published under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

Status: **not started.** Building v0 is Milestone 1.

## What it will contain

| Part | Plan |
| --- | --- |
| Characters | 9 original characters: 3 in a 90s cel-shaded anime style, 3 in a modern anime style, 3 photoreal. Photoreal characters are fictional and must not resemble real people. |
| Looks | 2 per character (for example, everyday and winter) |
| Bible images | Front, side, back and close-up for each look |
| Clips | About 150 short clips made with free daily generator allowances |
| Planted errors | Copies of clean shots changed on purpose: item recolored, prop removed, hair color changed, a different character spliced in |
| Labels | Every shot × character: `match`, `off_model`, `intended_change` or `absent`. Labeled twice on different days, disagreements settled. |
| Split | About 30% for tuning thresholds (`calibration/`), 70% held back for published results (`test/`) |

## Layout

```text
bench/
├─ characters/<id>/<look>/      # bible images
├─ clips/<split>/<clip>.mp4
├─ labels/<split>.csv           # clip, shot, character, look, label, planted_error
├─ DATASHEET.md                 # how it was made, tools used, known gaps
└─ eval.py                      # precision/recall per style (Milestone 2)
```

## Rules

- Before adding a clip, confirm the generator's terms allow publishing its output.
- Never tune on `test/`. Thresholds come from `calibration/` only.
- Planted errors are recorded in the labels file with what was changed, so results can be broken down by error type.
