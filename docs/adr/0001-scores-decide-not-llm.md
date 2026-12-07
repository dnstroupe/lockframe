# 1. Measured scores decide pass or fail, not an LLM

Date: 2026-12-06 · Status: accepted

## Context
Existing continuity checkers ask an AI model to look at frames and judge them. That judgment can't be calibrated, reproduced exactly, or tested against a labeled set in CI.

## Decision
The verdict comes only from embedding similarities, per-look thresholds and explicit flag rules. An LLM may write a note for a flag that already exists. It cannot create, remove or change a flag.

## Consequences
- Accuracy can be measured and published, and a regression fails CI.
- Notes are optional, so the tool works offline and with no API key.
- Some drift an LLM might describe (an expression change, say) won't be caught unless a measure captures it.
