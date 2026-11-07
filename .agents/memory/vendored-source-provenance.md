---
name: Vendored source provenance
description: Preserve research provenance when nested Git metadata is not retained by project snapshots.
---

Do not use `git -C vendor-directory rev-parse HEAD` as the sole upstream identity check.

**Why:** A cloned vendor repository lost its nested Git metadata after a project checkpoint. Git then silently traversed to the outer project and reported the outer commit instead of the upstream source commit.

**How to apply:** Verify vendored source bytes against a pinned upstream archive and retain a source-hash manifest. Check the Git top-level directory before trusting a nested repository's HEAD. Do not overwrite or reset source merely because the reported HEAD changed.
