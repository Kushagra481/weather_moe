---
name: Research baseline compiler compatibility
description: User-approved scope of compiler compatibility changes for native SLAM experiments.
---

Preserve pristine ORB-SLAM2 source and apply compiler-only corrections identically to separate baseline and MoE copies. Label measured results as compiler-compatible source variants, not byte-unmodified upstream builds.

**Why:** The user explicitly approved compile-only patches after the current compiler rejected an upstream allocator type. Algorithm changes were not approved as part of that decision.

**How to apply:** Retain reviewable compatibility diffs and source provenance. Do not alter tracking, mapping, loop-closing logic, or original upstream bytes under the compiler-compatibility allowance.
