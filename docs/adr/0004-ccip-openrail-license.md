# 4. Use CCIP despite its OpenRAIL license

Date: 2026-12-06 · Status: accepted

## Context
CCIP (DeepGHS) is purpose-built to tell whether two anime images show the same character, which is the core anime use case. It is released under OpenRAIL, which allows broad use but carries use restrictions, unlike the Apache, MIT and BSD licenses of the other models. InsightFace was ruled out entirely because its pretrained models are for non-commercial research only.

## Decision
Use CCIP as the default anime identity model, state its license plainly in the README and `lockframe doctor`, and keep it behind the `Embedder` interface so it can be replaced.

## Consequences
- Users and contributors see the license before they use it.
- If the license becomes a problem, DINOv2 alone remains a working fallback, with lower expected accuracy on anime styles (to be measured on the bench).
