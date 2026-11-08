---
name: Native repetition pairing
description: Why paired uncertainty must stay within one randomized native experiment.
---

Do not retrospectively pair separately launched baseline and MoE experiments merely because their seeds and model hashes match.

**Why:** Pairing relies on adjacent executions with randomized, balanced first position to reduce shared-container timing drift. Equal seeds alone do not restore that experimental control across separate launches.

**How to apply:** Preserve the experiment boundary when aggregating or extending reports. Resample complete matched native run pairs for uncertainty, not the highly correlated frames inside a trajectory. These intervals describe repeatability on the recorded sequence, not a population of independent weather datasets.
