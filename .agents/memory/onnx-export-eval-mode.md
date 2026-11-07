---
name: ONNX export evaluation mode
description: Avoid false PyTorch/ONNX parity mismatches caused by shared submodule training-state restoration.
---

Explicitly put every export wrapper in evaluation mode before export, and reset the original model to evaluation mode before parity inference.

**Why:** A newly constructed wrapper defaults to training mode even when its reused encoder/router are in evaluation mode. The legacy exporter can restore that wrapper state recursively after export, re-enabling dropout and training-mode batch normalization in the original shared model. This produced a large parity error despite correct exported weights.

**How to apply:** Apply this whenever wrapping existing trained submodules for separate ONNX exports. Keep a numerical parity check that fails on mismatches rather than widening tolerances.
