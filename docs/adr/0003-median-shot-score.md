# 3. A shot's score is the median of its frames

Date: 2026-12-06 · Status: accepted

## Context
Generated clips often have one blurred or mid-motion frame. A mean lets that frame drag a shot below its threshold; a minimum makes it fail outright.

## Decision
Score each sampled frame, then take the median for the shot.

## Consequences
- One bad frame can't fail a shot on its own.
- Drift that lasts only one frame of three can be missed. Raising `sample_frames` reduces this, at a speed cost.
