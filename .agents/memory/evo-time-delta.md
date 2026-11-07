---
name: Time-based relative pose error
description: Avoid silently substituting frame-based RPE for fixed-time RPE in this research benchmark.
---

Validate metric delta support by executing it, not merely by checking that a unit enum exists.

**Why:** The installed evo exposes `Unit.seconds` but rejects it at RPE execution. Silently switching to frames would change the benchmark definition and make reported one-second drift incorrect.

**How to apply:** Preserve explicit nearest-timestamp one-second SE(3) pairing with stated tolerance for time-based RPE. Validate it against evo on uniformly one-second-sampled analytic test trajectories. Keep this correctness test separate from actual SLAM measurements.
