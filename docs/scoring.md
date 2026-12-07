# How scoring works

Lockframe decides pass or fail from measurements. An optional AI note can explain a flag, but it never changes the verdict.

1. **Sample frames.** By default 3 per shot: first, middle and last. Fixed seed, so results repeat.
2. **Find characters.** Faces, heads and bodies are detected. Crops that are too small or too blurry are skipped and counted as "not checked."
3. **Embed.** Each crop gets an identity vector (CCIP for anime, SFace for live action) and a DINOv2 vector.
4. **Match to the bible.** Each crop goes to its closest look. If the best match is weak, or too close to a *different* character's best match, the crop is marked unknown instead of guessed.
5. **Score.** A shot's score for a look is the median of its frame scores, so one bad frame can't fail a shot. Measures combine with the weights in `lockframe.yaml`. A missing measure (no visible face, say) is left out and the other weights are rescaled.
6. **Calibrate.** Each look's reference images are compared with each other. The threshold is their mean similarity minus `k` standard deviations, never below `floor`. A character drawn very consistently gets a tight threshold; one with varied references gets a looser one.
7. **Flag.**
   - `off_model`: the shot's score is below the look's threshold.
   - `jump`: the character changes sharply from their previous shot (cosine distance above `jump`), even if both shots pass.
   - `color`: main colors drift past a set limit (experimental in v1).
   - Severity: low under 0.05 past the line, medium from 0.05, high from 0.15.
8. **Waive.** Intended changes go in `lockframe.waivers.yaml` with a reason. Waived flags stay in the report, marked as waived.

The code for steps 4 to 8 lives in `src/lockframe/score/` and has no file or network access, so it is tested directly with plain arrays.

The defaults for `k`, `floor`, `jump`, `min_similarity` and `margin` are placeholders until they are tuned on the calibration split of Lockframe Bench in Milestone 2.
