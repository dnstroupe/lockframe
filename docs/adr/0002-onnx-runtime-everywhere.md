# 2. ONNX Runtime for every model

Date: 2026-12-06 · Status: accepted

## Context
The models come from different projects (DeepGHS, Meta, OpenCV). Shipping PyTorch for some and OpenCV DNN for others would make installs heavy and behavior uneven across machines.

## Decision
Every model is loaded as an ONNX file through ONNX Runtime, pinned in `models.toml` by SHA-256.

## Consequences
- One runtime on Windows, macOS and Linux, CPU or GPU.
- The same files can run in a browser later through ONNX Runtime Web for the hosted demo.
- Models without an ONNX export must be converted once, and the converted file pinned.
