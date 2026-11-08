# Test results — weather-adaptive ORB-SLAM2

This file contains only observed execution results. Missing SLAM trajectories are not replaced with inferred or simulated results.
Unless otherwise stated, retained-evidence paths are relative to `weather-adaptive-orbslam/`.

## Key findings from actual runs

- 84 repeated-run attempts retained: 84 completed and 0 failed/incomplete. 98 actual native executions across all retained evidence; older blocked attempts also remain visible.
- Original single-run measurements and narrative are preserved unchanged in `results/single_run_summary.csv` and `results/single_run_report.md`. They are not counted as additional paired repetitions.
- Full-sequence MoE results are **in-sample diagnostics**. Only the contiguous held-out test rows assess generalization within this synthetic-weather sequence.
- The fixed checkpoint is a short smoke-validation training run, not a converged model. No real-weather or industry-leading result is claimed.
- Held-out paired median ATE decreased in 2/6 cohorts and increased in 4/6. Inspect the variation and paired intervals below; this is not a significance claim.
- ATE paired intervals include zero in 3/6 held-out cohorts. Small single-run differences do not establish a uniform accuracy improvement.
- Held-out paired median TrackRGBD overhead (MoE minus baseline): 1.937 to 2.897 ms. 6/6 descriptive intervals are above zero. These remain shared-container timing observations.

## Repeated-run protocol and uncertainty

- Default: six repetitions, with three baseline-first and three MoE-first pairs per condition. Seeded randomization changes condition/mode execution order, never chronological frame order.
- Each adjacent baseline/MoE pair uses the same recorded native seed; seeds vary across repetitions. Schedules, execution position and per-run seeds are retained. Mapping/loop-closing threads remain nondeterministic.
- Checkpoint, ONNX and executable SHA-256 values are pinned by `results/repetition_hash_lock.json` and checked before and after each native process. No retraining or recompilation was used.
- Cohorts are separated by experiment, condition, split, source variant, checkpoint, executable and protocol hashes. Full and held-out results never share an aggregate. Hashes below identify cohorts; CSV/JSON files contain complete identities and member run IDs.
- Medians, sample standard deviation (std), interquartile range (iqr), median absolute deviation (mad) and range describe variation **between runs**, not between frames. Latency metrics summarize per-run TrackRGBD statistics.
- Paired deltas are MoE minus baseline (negative is lower error/latency). The 95% percentile bootstrap interval resamples entire matched run pairs 20,000 times with seed 2026 and estimates the median paired delta. One available pair has no uncertainty interval.
- Six pairs are a small sample. These are descriptive, unadjusted intervals across several metrics/conditions, not proof of statistical significance or real-weather robustness. Shared-container latency is not isolated hardware performance.
- Failed, interrupted and unavailable measurements remain in raw tables and attempt/exclusion counts. They are not replaced with zero or included as successful measurements. No best-run selection is performed.

### Repeated-run medians and variation

| experiment_id | condition | split | mode | source_variant | checkpoint_sha256 | evaluation_scope | metric | attempts | available_runs | unavailable_runs | median | std | iqr | mad | min | max |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 20261108T060525035370Z | clean | test | baseline | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | ate_rmse_m | 6 | 6 | 0 | 0.00600829 | 0.000244194 | 0.00027179 | 0.000107525 | 0.00588942 | 0.00651805 |
| 20261108T060525035370Z | clean | test | baseline | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | rpe_translation_rmse_m_1s | 6 | 6 | 0 | 0.0104055 | 0.000448781 | 0.000564298 | 9.86483e-05 | 0.0102928 | 0.0113417 |
| 20261108T060525035370Z | clean | test | baseline | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | rpe_rotation_rmse_deg_1s | 6 | 6 | 0 | 0.554598 | 0.0189725 | 0.0293661 | 0.0184067 | 0.534995 | 0.581321 |
| 20261108T060525035370Z | clean | test | baseline | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | tracking_mean_ms | 6 | 6 | 0 | 14.1174 | 0.277064 | 0.426148 | 0.155231 | 13.9416 | 14.5936 |
| 20261108T060525035370Z | clean | test | baseline | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | tracking_median_ms | 6 | 6 | 0 | 13.7708 | 0.149972 | 0.137875 | 0.089182 | 13.5987 | 14.0092 |
| 20261108T060525035370Z | clean | test | baseline | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | tracking_p95_ms | 6 | 6 | 0 | 16.9922 | 1.82163 | 2.31014 | 0.80504 | 15.8853 | 20.4664 |
| 20261108T060525035370Z | clean | test | baseline | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | tracking_p99_ms | 6 | 6 | 0 | 22.5823 | 2.18988 | 3.18839 | 1.58784 | 18.8446 | 24.2358 |
| 20261108T060525035370Z | clean | test | moe | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | ate_rmse_m | 6 | 6 | 0 | 0.00596952 | 9.62977e-05 | 9.67332e-05 | 4.98471e-05 | 0.0058691 | 0.00613819 |
| 20261108T060525035370Z | clean | test | moe | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | rpe_translation_rmse_m_1s | 6 | 6 | 0 | 0.0105834 | 0.000136959 | 0.000199952 | 0.000119181 | 0.0103693 | 0.0107154 |
| 20261108T060525035370Z | clean | test | moe | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | rpe_rotation_rmse_deg_1s | 6 | 6 | 0 | 0.557895 | 0.00874694 | 0.00828675 | 0.00537434 | 0.546137 | 0.57104 |
| 20261108T060525035370Z | clean | test | moe | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | tracking_mean_ms | 6 | 6 | 0 | 16.6565 | 0.283012 | 0.353799 | 0.184898 | 16.2547 | 17.0093 |
| 20261108T060525035370Z | clean | test | moe | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | tracking_median_ms | 6 | 6 | 0 | 16.1208 | 0.264417 | 0.247359 | 0.137356 | 15.8856 | 16.6251 |
| 20261108T060525035370Z | clean | test | moe | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | tracking_p95_ms | 6 | 6 | 0 | 19.3793 | 0.806194 | 0.411521 | 0.247598 | 19.0532 | 21.2442 |
| 20261108T060525035370Z | clean | test | moe | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | tracking_p99_ms | 6 | 6 | 0 | 23.0857 | 1.36423 | 1.05581 | 0.670889 | 21.6494 | 25.6331 |
| 20261108T060525035370Z | fog | test | baseline | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | ate_rmse_m | 6 | 6 | 0 | 0.00603086 | 0.00030256 | 0.000426343 | 0.000167881 | 0.00549739 | 0.00623768 |
| 20261108T060525035370Z | fog | test | baseline | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | rpe_translation_rmse_m_1s | 6 | 6 | 0 | 0.0102864 | 0.000326022 | 0.00044691 | 0.000279491 | 0.00982431 | 0.010675 |
| 20261108T060525035370Z | fog | test | baseline | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | rpe_rotation_rmse_deg_1s | 6 | 6 | 0 | 0.557754 | 0.0200935 | 0.034606 | 0.0155134 | 0.529523 | 0.573596 |
| 20261108T060525035370Z | fog | test | baseline | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | tracking_mean_ms | 6 | 6 | 0 | 12.5487 | 0.651536 | 0.877446 | 0.208702 | 12.2054 | 13.7319 |
| 20261108T060525035370Z | fog | test | baseline | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | tracking_median_ms | 6 | 6 | 0 | 12.4269 | 0.295511 | 0.346653 | 0.196278 | 11.8939 | 12.6886 |
| 20261108T060525035370Z | fog | test | baseline | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | tracking_p95_ms | 6 | 6 | 0 | 14.9919 | 2.45398 | 3.50968 | 0.956929 | 13.9882 | 19.7448 |
| 20261108T060525035370Z | fog | test | baseline | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | tracking_p99_ms | 6 | 6 | 0 | 20.0639 | 11.4544 | 9.22793 | 3.74742 | 16.1299 | 46.0964 |
| 20261108T060525035370Z | fog | test | moe | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | ate_rmse_m | 6 | 6 | 0 | 0.00614666 | 0.000100908 | 0.000113715 | 4.62793e-05 | 0.00593606 | 0.00619575 |
| 20261108T060525035370Z | fog | test | moe | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | rpe_translation_rmse_m_1s | 6 | 6 | 0 | 0.0107329 | 0.00027131 | 0.000348933 | 0.000176477 | 0.0103089 | 0.0110027 |
| 20261108T060525035370Z | fog | test | moe | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | rpe_rotation_rmse_deg_1s | 6 | 6 | 0 | 0.597093 | 0.0123085 | 0.0147937 | 0.00935356 | 0.577561 | 0.61129 |
| 20261108T060525035370Z | fog | test | moe | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | tracking_mean_ms | 6 | 6 | 0 | 15.1169 | 0.460557 | 0.29372 | 0.176858 | 14.686 | 16.0224 |
| 20261108T060525035370Z | fog | test | moe | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | tracking_median_ms | 6 | 6 | 0 | 14.6913 | 0.37613 | 0.371244 | 0.231774 | 14.3599 | 15.4045 |
| 20261108T060525035370Z | fog | test | moe | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | tracking_p95_ms | 6 | 6 | 0 | 18.7882 | 1.59248 | 1.817 | 1.13278 | 17.195 | 21.4871 |
| 20261108T060525035370Z | fog | test | moe | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | tracking_p99_ms | 6 | 6 | 0 | 23.6633 | 3.07664 | 3.64196 | 1.84197 | 20.8625 | 28.9198 |
| 20261108T060525035370Z | low_light | test | baseline | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | ate_rmse_m | 6 | 6 | 0 | 0.00648996 | 0.000201484 | 0.00021486 | 0.000122751 | 0.00630372 | 0.00686238 |
| 20261108T060525035370Z | low_light | test | baseline | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | rpe_translation_rmse_m_1s | 6 | 6 | 0 | 0.0114315 | 0.00033298 | 0.000509239 | 0.000246382 | 0.0108823 | 0.0116889 |
| 20261108T060525035370Z | low_light | test | baseline | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | rpe_rotation_rmse_deg_1s | 6 | 6 | 0 | 0.608785 | 0.0182988 | 0.0210956 | 0.0129457 | 0.575263 | 0.625071 |
| 20261108T060525035370Z | low_light | test | baseline | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | tracking_mean_ms | 6 | 6 | 0 | 15.5283 | 0.356016 | 0.162311 | 0.105283 | 15.0761 | 16.1735 |
| 20261108T060525035370Z | low_light | test | baseline | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | tracking_median_ms | 6 | 6 | 0 | 15.2577 | 0.209673 | 0.25121 | 0.145154 | 14.9941 | 15.5689 |
| 20261108T060525035370Z | low_light | test | baseline | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | tracking_p95_ms | 6 | 6 | 0 | 18.3056 | 1.01965 | 1.25886 | 0.726432 | 17.3899 | 20.1167 |
| 20261108T060525035370Z | low_light | test | baseline | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | tracking_p99_ms | 6 | 6 | 0 | 22.387 | 4.66221 | 2.01385 | 1.11917 | 21.0252 | 33.2084 |
| 20261108T060525035370Z | low_light | test | moe | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | ate_rmse_m | 6 | 6 | 0 | 0.00679964 | 0.000188428 | 0.000194235 | 0.000127624 | 0.0064591 | 0.00697409 |
| 20261108T060525035370Z | low_light | test | moe | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | rpe_translation_rmse_m_1s | 6 | 6 | 0 | 0.0119495 | 0.000147129 | 0.00016274 | 2.81672e-05 | 0.0116258 | 0.0119845 |
| 20261108T060525035370Z | low_light | test | moe | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | rpe_rotation_rmse_deg_1s | 6 | 6 | 0 | 0.644986 | 0.0147261 | 0.0174662 | 0.0112441 | 0.626389 | 0.665734 |
| 20261108T060525035370Z | low_light | test | moe | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | tracking_mean_ms | 6 | 6 | 0 | 18.4581 | 0.436299 | 0.214552 | 0.140635 | 17.6391 | 18.9707 |
| 20261108T060525035370Z | low_light | test | moe | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | tracking_median_ms | 6 | 6 | 0 | 17.6161 | 0.312929 | 0.321841 | 0.191667 | 17.1103 | 18.0086 |
| 20261108T060525035370Z | low_light | test | moe | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | tracking_p95_ms | 6 | 6 | 0 | 22.5374 | 1.93227 | 1.74768 | 1.10679 | 19.256 | 24.8687 |
| 20261108T060525035370Z | low_light | test | moe | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | tracking_p99_ms | 6 | 6 | 0 | 29.2318 | 5.39491 | 6.95003 | 2.86886 | 25.8929 | 39.6329 |
| 20261108T060525035370Z | motion_blur | test | baseline | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | ate_rmse_m | 6 | 6 | 0 | 0.00632245 | 0.000281716 | 0.000366897 | 0.000211178 | 0.00589743 | 0.00664882 |
| 20261108T060525035370Z | motion_blur | test | baseline | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | rpe_translation_rmse_m_1s | 6 | 6 | 0 | 0.0107482 | 0.000418929 | 0.000558727 | 0.000270616 | 0.0100109 | 0.0110913 |
| 20261108T060525035370Z | motion_blur | test | baseline | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | rpe_rotation_rmse_deg_1s | 6 | 6 | 0 | 0.586217 | 0.0199176 | 0.0224282 | 0.0132196 | 0.553227 | 0.608867 |
| 20261108T060525035370Z | motion_blur | test | baseline | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | tracking_mean_ms | 6 | 6 | 0 | 13.2201 | 0.481909 | 0.61389 | 0.266405 | 12.9443 | 14.1493 |
| 20261108T060525035370Z | motion_blur | test | baseline | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | tracking_median_ms | 6 | 6 | 0 | 12.9311 | 0.234516 | 0.36876 | 0.137288 | 12.7684 | 13.3037 |
| 20261108T060525035370Z | motion_blur | test | baseline | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | tracking_p95_ms | 6 | 6 | 0 | 15.2132 | 2.49851 | 2.79348 | 0.631365 | 14.4684 | 20.6886 |
| 20261108T060525035370Z | motion_blur | test | baseline | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | tracking_p99_ms | 6 | 6 | 0 | 19.6984 | 2.76562 | 4.25644 | 2.11584 | 16.744 | 23.3789 |
| 20261108T060525035370Z | motion_blur | test | moe | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | ate_rmse_m | 6 | 6 | 0 | 0.00587501 | 0.000308058 | 0.000106297 | 6.99243e-05 | 0.00539642 | 0.00635454 |
| 20261108T060525035370Z | motion_blur | test | moe | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | rpe_translation_rmse_m_1s | 6 | 6 | 0 | 0.0100803 | 0.000292195 | 0.000251915 | 0.000165578 | 0.00953397 | 0.0103725 |
| 20261108T060525035370Z | motion_blur | test | moe | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | rpe_rotation_rmse_deg_1s | 6 | 6 | 0 | 0.568028 | 0.0171401 | 0.0259575 | 0.0149232 | 0.547071 | 0.58964 |
| 20261108T060525035370Z | motion_blur | test | moe | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | tracking_mean_ms | 6 | 6 | 0 | 15.3461 | 0.356316 | 0.254047 | 0.15669 | 14.6831 | 15.7461 |
| 20261108T060525035370Z | motion_blur | test | moe | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | tracking_median_ms | 6 | 6 | 0 | 14.8926 | 0.262533 | 0.274871 | 0.163056 | 14.4773 | 15.2214 |
| 20261108T060525035370Z | motion_blur | test | moe | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | tracking_p95_ms | 6 | 6 | 0 | 18.5312 | 1.69545 | 2.30649 | 1.5198 | 16.4873 | 20.829 |
| 20261108T060525035370Z | motion_blur | test | moe | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | tracking_p99_ms | 6 | 6 | 0 | 22.4982 | 2.89182 | 5.00874 | 2.68134 | 18.6493 | 25.1895 |
| 20261108T060525035370Z | rain | test | baseline | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | ate_rmse_m | 6 | 6 | 0 | 0.00595579 | 8.35962e-05 | 6.70172e-05 | 3.99526e-05 | 0.0058726 | 0.00611283 |
| 20261108T060525035370Z | rain | test | baseline | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | rpe_translation_rmse_m_1s | 6 | 6 | 0 | 0.0101204 | 0.000244323 | 0.000367047 | 0.000148015 | 0.00994818 | 0.0105286 |
| 20261108T060525035370Z | rain | test | baseline | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | rpe_rotation_rmse_deg_1s | 6 | 6 | 0 | 0.559761 | 0.0062536 | 0.00233947 | 0.0015074 | 0.546937 | 0.565657 |
| 20261108T060525035370Z | rain | test | baseline | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | tracking_mean_ms | 6 | 6 | 0 | 14.0394 | 0.362738 | 0.400802 | 0.113553 | 13.2528 | 14.1616 |
| 20261108T060525035370Z | rain | test | baseline | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | tracking_median_ms | 6 | 6 | 0 | 13.4419 | 0.288587 | 0.049539 | 0.0298555 | 12.8677 | 13.7555 |
| 20261108T060525035370Z | rain | test | baseline | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | tracking_p95_ms | 6 | 6 | 0 | 18.4825 | 1.68124 | 2.13891 | 1.28368 | 16.2255 | 20.7456 |
| 20261108T060525035370Z | rain | test | baseline | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | tracking_p99_ms | 6 | 6 | 0 | 20.841 | 2.26369 | 3.53134 | 1.41225 | 19.1046 | 24.4515 |
| 20261108T060525035370Z | rain | test | moe | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | ate_rmse_m | 6 | 6 | 0 | 0.00615614 | 0.000101045 | 0.000127671 | 7.70599e-05 | 0.00600178 | 0.0062742 |
| 20261108T060525035370Z | rain | test | moe | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | rpe_translation_rmse_m_1s | 6 | 6 | 0 | 0.0105033 | 0.000341473 | 0.000296077 | 0.00011932 | 0.0102885 | 0.011228 |
| 20261108T060525035370Z | rain | test | moe | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | rpe_rotation_rmse_deg_1s | 6 | 6 | 0 | 0.592768 | 0.012774 | 0.00988937 | 0.00654407 | 0.582224 | 0.617668 |
| 20261108T060525035370Z | rain | test | moe | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | tracking_mean_ms | 6 | 6 | 0 | 16.478 | 0.670604 | 0.531591 | 0.348042 | 15.9197 | 17.8285 |
| 20261108T060525035370Z | rain | test | moe | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | tracking_median_ms | 6 | 6 | 0 | 15.836 | 0.476206 | 0.471679 | 0.144916 | 15.626 | 16.8725 |
| 20261108T060525035370Z | rain | test | moe | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | tracking_p95_ms | 6 | 6 | 0 | 20.2792 | 1.97904 | 2.93895 | 1.74199 | 18.2299 | 23.2179 |
| 20261108T060525035370Z | rain | test | moe | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | tracking_p99_ms | 6 | 6 | 0 | 22.6718 | 8.25192 | 7.03821 | 1.47032 | 20.8777 | 41.9492 |
| 20261108T060525035370Z | rain_low_light | test | baseline | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | ate_rmse_m | 6 | 6 | 0 | 0.00615922 | 0.000252276 | 0.000274872 | 0.000149086 | 0.00594386 | 0.00662857 |
| 20261108T060525035370Z | rain_low_light | test | baseline | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | rpe_translation_rmse_m_1s | 6 | 6 | 0 | 0.0106929 | 0.000378537 | 0.000569642 | 0.000356898 | 0.0101615 | 0.0111058 |
| 20261108T060525035370Z | rain_low_light | test | baseline | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | rpe_rotation_rmse_deg_1s | 6 | 6 | 0 | 0.580057 | 0.00630869 | 0.0106105 | 0.00450151 | 0.575232 | 0.58953 |
| 20261108T060525035370Z | rain_low_light | test | baseline | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | tracking_mean_ms | 6 | 6 | 0 | 16.1121 | 0.718234 | 1.10526 | 0.581443 | 15.4028 | 17.0969 |
| 20261108T060525035370Z | rain_low_light | test | baseline | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | tracking_median_ms | 6 | 6 | 0 | 15.3246 | 0.240284 | 0.211729 | 0.112282 | 15.1108 | 15.7855 |
| 20261108T060525035370Z | rain_low_light | test | baseline | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | tracking_p95_ms | 6 | 6 | 0 | 20.6675 | 3.1299 | 3.84682 | 2.49736 | 17.79 | 26.0016 |
| 20261108T060525035370Z | rain_low_light | test | baseline | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | tracking_p99_ms | 6 | 6 | 0 | 25.1208 | 8.21876 | 7.73636 | 3.79642 | 20.0641 | 42.4397 |
| 20261108T060525035370Z | rain_low_light | test | moe | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | ate_rmse_m | 6 | 6 | 0 | 0.0064011 | 0.000106669 | 0.00013598 | 3.65832e-05 | 0.00635069 | 0.00661449 |
| 20261108T060525035370Z | rain_low_light | test | moe | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | rpe_translation_rmse_m_1s | 6 | 6 | 0 | 0.011155 | 0.000244769 | 0.000300231 | 0.000172393 | 0.0108784 | 0.0115311 |
| 20261108T060525035370Z | rain_low_light | test | moe | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | rpe_rotation_rmse_deg_1s | 6 | 6 | 0 | 0.601194 | 0.0125407 | 0.0190067 | 0.0110416 | 0.586892 | 0.618282 |
| 20261108T060525035370Z | rain_low_light | test | moe | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | tracking_mean_ms | 6 | 6 | 0 | 18.825 | 0.544811 | 0.800672 | 0.251267 | 17.8305 | 19.124 |
| 20261108T060525035370Z | rain_low_light | test | moe | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | tracking_median_ms | 6 | 6 | 0 | 17.8968 | 0.266638 | 0.331997 | 0.17987 | 17.5181 | 18.2385 |
| 20261108T060525035370Z | rain_low_light | test | moe | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | tracking_p95_ms | 6 | 6 | 0 | 23.2677 | 1.94042 | 2.89956 | 1.387 | 20.1536 | 24.8813 |
| 20261108T060525035370Z | rain_low_light | test | moe | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | tracking_p99_ms | 6 | 6 | 0 | 27.8874 | 5.9095 | 3.39413 | 2.13317 | 24.337 | 41.0686 |
| 20261108T061516402290Z | clean | full | baseline | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | full-sequence comparator | ate_rmse_m | 6 | 6 | 0 | 0.00982068 | 0.000150123 | 0.000132792 | 7.8275e-05 | 0.00957077 | 0.0100008 |
| 20261108T061516402290Z | clean | full | baseline | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | full-sequence comparator | rpe_translation_rmse_m_1s | 6 | 6 | 0 | 0.015805 | 0.000269347 | 0.000426326 | 0.000229666 | 0.0153965 | 0.0160426 |
| 20261108T061516402290Z | clean | full | baseline | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | full-sequence comparator | rpe_rotation_rmse_deg_1s | 6 | 6 | 0 | 1.01704 | 0.00827684 | 0.00889878 | 0.00426372 | 0.999881 | 1.0214 |
| 20261108T061516402290Z | clean | full | baseline | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | full-sequence comparator | tracking_mean_ms | 6 | 6 | 0 | 15.3729 | 0.150794 | 0.206858 | 0.119425 | 15.1313 | 15.5236 |
| 20261108T061516402290Z | clean | full | baseline | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | full-sequence comparator | tracking_median_ms | 6 | 6 | 0 | 14.9426 | 0.139445 | 0.132982 | 0.0804805 | 14.7185 | 15.1232 |
| 20261108T061516402290Z | clean | full | baseline | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | full-sequence comparator | tracking_p95_ms | 6 | 6 | 0 | 19.8369 | 0.533798 | 0.27825 | 0.17556 | 18.7844 | 20.3455 |
| 20261108T061516402290Z | clean | full | baseline | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | full-sequence comparator | tracking_p99_ms | 6 | 6 | 0 | 26.3924 | 1.45494 | 2.12731 | 1.26259 | 24.3823 | 28.0899 |
| 20261108T061516402290Z | clean | full | moe | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | in-sample diagnostic | ate_rmse_m | 6 | 6 | 0 | 0.00969876 | 0.000174762 | 0.000232463 | 0.000118869 | 0.00940309 | 0.0098476 |
| 20261108T061516402290Z | clean | full | moe | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | in-sample diagnostic | rpe_translation_rmse_m_1s | 6 | 6 | 0 | 0.0154438 | 0.000229143 | 0.000305779 | 0.000179391 | 0.0151035 | 0.0157046 |
| 20261108T061516402290Z | clean | full | moe | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | in-sample diagnostic | rpe_rotation_rmse_deg_1s | 6 | 6 | 0 | 1.0091 | 0.0113234 | 0.0160351 | 0.00924584 | 0.994984 | 1.02398 |
| 20261108T061516402290Z | clean | full | moe | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | in-sample diagnostic | tracking_mean_ms | 6 | 6 | 0 | 17.7433 | 0.158953 | 0.259929 | 0.119181 | 17.6127 | 17.9813 |
| 20261108T061516402290Z | clean | full | moe | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | in-sample diagnostic | tracking_median_ms | 6 | 6 | 0 | 17.2743 | 0.156618 | 0.222628 | 0.0589918 | 17.1815 | 17.5486 |
| 20261108T061516402290Z | clean | full | moe | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | in-sample diagnostic | tracking_p95_ms | 6 | 6 | 0 | 22.4272 | 0.632045 | 0.322484 | 0.212762 | 21.8981 | 23.7186 |
| 20261108T061516402290Z | clean | full | moe | compiler_compatibility | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | in-sample diagnostic | tracking_p99_ms | 6 | 6 | 0 | 29.0561 | 1.06669 | 1.764 | 1.03698 | 27.6767 | 30.1972 |

### Paired uncertainty

| experiment_id | condition | split | checkpoint_sha256 | evaluation_scope | metric | available_pairs | excluded_pairs | delta_median | delta_std | ci95_low | ci95_high | uncertainty_status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 20261108T060525035370Z | clean | test | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | ate_rmse_m | 6 | 0 | -6.10407e-05 | 0.000165116 | -0.000314147 | 2.46291e-05 | descriptive; small sample |
| 20261108T060525035370Z | clean | test | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | rpe_translation_rmse_m_1s | 6 | 0 | 9.69085e-05 | 0.000481634 | -0.00066303 | 0.000351072 | descriptive; small sample |
| 20261108T060525035370Z | clean | test | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | rpe_rotation_rmse_deg_1s | 6 | 0 | 0.0042713 | 0.017077 | -0.017474 | 0.0185512 | descriptive; small sample |
| 20261108T060525035370Z | clean | test | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | tracking_mean_ms | 6 | 0 | 2.36329 | 0.3311 | 2.13176 | 2.8239 | descriptive; small sample |
| 20261108T060525035370Z | clean | test | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | tracking_median_ms | 6 | 0 | 2.43597 | 0.35943 | 2.08936 | 2.82495 | descriptive; small sample |
| 20261108T060525035370Z | clean | test | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | tracking_p95_ms | 6 | 0 | 2.46992 | 1.46537 | 0.180239 | 3.1922 | descriptive; small sample |
| 20261108T060525035370Z | clean | test | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | tracking_p99_ms | 6 | 0 | 0.0815812 | 2.87749 | -1.38032 | 4.65831 | descriptive; small sample |
| 20261108T060525035370Z | fog | test | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | ate_rmse_m | 6 | 0 | 0.000131975 | 0.000213943 | -2.19663e-05 | 0.000437859 | descriptive; small sample |
| 20261108T060525035370Z | fog | test | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | rpe_translation_rmse_m_1s | 6 | 0 | 0.000307497 | 0.000228717 | 0.000238343 | 0.000709411 | descriptive; small sample |
| 20261108T060525035370Z | fog | test | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | rpe_rotation_rmse_deg_1s | 6 | 0 | 0.0391775 | 0.0215712 | 0.0192073 | 0.0646229 | descriptive; small sample |
| 20261108T060525035370Z | fog | test | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | tracking_mean_ms | 6 | 0 | 2.38876 | 0.428784 | 1.87834 | 2.6929 | descriptive; small sample |
| 20261108T060525035370Z | fog | test | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | tracking_median_ms | 6 | 0 | 2.3989 | 0.471073 | 1.92601 | 2.88334 | descriptive; small sample |
| 20261108T060525035370Z | fog | test | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | tracking_p95_ms | 6 | 0 | 2.54109 | 1.52367 | 1.42494 | 4.52971 | descriptive; small sample |
| 20261108T060525035370Z | fog | test | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | tracking_p99_ms | 6 | 0 | 3.53519 | 12.6321 | -13.5413 | 8.63194 | descriptive; small sample |
| 20261108T060525035370Z | low_light | test | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | ate_rmse_m | 6 | 0 | 0.000344104 | 0.000307528 | -0.000123903 | 0.000528868 | descriptive; small sample |
| 20261108T060525035370Z | low_light | test | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | rpe_translation_rmse_m_1s | 6 | 0 | 0.000466316 | 0.000433211 | 8.55826e-05 | 0.000984366 | descriptive; small sample |
| 20261108T060525035370Z | low_light | test | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | rpe_rotation_rmse_deg_1s | 6 | 0 | 0.0297354 | 0.0310835 | 0.0118011 | 0.0741013 | descriptive; small sample |
| 20261108T060525035370Z | low_light | test | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | tracking_mean_ms | 6 | 0 | 2.89717 | 0.577502 | 2.13772 | 3.42014 | descriptive; small sample |
| 20261108T060525035370Z | low_light | test | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | tracking_median_ms | 6 | 0 | 2.45351 | 0.336926 | 1.88093 | 2.56885 | descriptive; small sample |
| 20261108T060525035370Z | low_light | test | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | tracking_p95_ms | 6 | 0 | 4.75279 | 2.6557 | 0.318262 | 5.8536 | descriptive; small sample |
| 20261108T060525035370Z | low_light | test | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | tracking_p99_ms | 6 | 0 | 6.5738 | 4.08116 | 3.17541 | 11.5148 | descriptive; small sample |
| 20261108T060525035370Z | motion_blur | test | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | ate_rmse_m | 6 | 0 | -0.000422689 | 0.000207477 | -0.000678907 | -0.000277242 | descriptive; small sample |
| 20261108T060525035370Z | motion_blur | test | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | rpe_translation_rmse_m_1s | 6 | 0 | -0.000618192 | 0.000318125 | -0.000965381 | -0.000347868 | descriptive; small sample |
| 20261108T060525035370Z | motion_blur | test | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | rpe_rotation_rmse_deg_1s | 6 | 0 | -0.0126913 | 0.0187483 | -0.0343659 | 0.00611996 | descriptive; small sample |
| 20261108T060525035370Z | motion_blur | test | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | tracking_mean_ms | 6 | 0 | 1.93687 | 0.427229 | 1.4774 | 2.33858 | descriptive; small sample |
| 20261108T060525035370Z | motion_blur | test | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | tracking_median_ms | 6 | 0 | 1.87498 | 0.196245 | 1.62522 | 2.02581 | descriptive; small sample |
| 20261108T060525035370Z | motion_blur | test | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | tracking_p95_ms | 6 | 0 | 2.42956 | 3.00198 | -0.875116 | 5.49227 | descriptive; small sample |
| 20261108T060525035370Z | motion_blur | test | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | tracking_p99_ms | 6 | 0 | 1.92253 | 2.53866 | -0.591868 | 4.68826 | descriptive; small sample |
| 20261108T060525035370Z | rain | test | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | ate_rmse_m | 6 | 0 | 0.000154108 | 0.000101768 | 0.000108654 | 0.000305457 | descriptive; small sample |
| 20261108T060525035370Z | rain | test | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | rpe_translation_rmse_m_1s | 6 | 0 | 0.00039155 | 0.000473334 | 4.98823e-05 | 0.000900869 | descriptive; small sample |
| 20261108T060525035370Z | rain | test | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | rpe_rotation_rmse_deg_1s | 6 | 0 | 0.034122 | 0.0154427 | 0.0203095 | 0.0527279 | descriptive; small sample |
| 20261108T060525035370Z | rain | test | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | tracking_mean_ms | 6 | 0 | 2.62917 | 0.775023 | 1.9755 | 3.64811 | descriptive; small sample |
| 20261108T060525035370Z | rain | test | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | tracking_median_ms | 6 | 0 | 2.50482 | 0.469086 | 2.24915 | 3.20911 | descriptive; small sample |
| 20261108T060525035370Z | rain | test | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | tracking_p95_ms | 6 | 0 | 1.59514 | 2.48789 | -0.267549 | 5.02384 | descriptive; small sample |
| 20261108T060525035370Z | rain | test | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | tracking_p99_ms | 6 | 0 | 2.74336 | 8.78549 | -1.11538 | 14.0144 | descriptive; small sample |
| 20261108T060525035370Z | rain_low_light | test | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | ate_rmse_m | 6 | 0 | 0.000289209 | 0.000182989 | 1.662e-05 | 0.000412741 | descriptive; small sample |
| 20261108T060525035370Z | rain_low_light | test | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | rpe_translation_rmse_m_1s | 6 | 0 | 0.000500741 | 0.000362823 | 0.000137744 | 0.000774142 | descriptive; small sample |
| 20261108T060525035370Z | rain_low_light | test | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | rpe_rotation_rmse_deg_1s | 6 | 0 | 0.0241396 | 0.012978 | 0.00634719 | 0.0302638 | descriptive; small sample |
| 20261108T060525035370Z | rain_low_light | test | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | tracking_mean_ms | 6 | 0 | 2.4404 | 0.958924 | 1.48313 | 3.49927 | descriptive; small sample |
| 20261108T060525035370Z | rain_low_light | test | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | tracking_median_ms | 6 | 0 | 2.30621 | 0.380659 | 2.19076 | 2.93332 | descriptive; small sample |
| 20261108T060525035370Z | rain_low_light | test | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | tracking_p95_ms | 6 | 0 | 3.14042 | 3.81365 | -2.28666 | 4.61653 | descriptive; small sample |
| 20261108T060525035370Z | rain_low_light | test | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | held-out test | tracking_p99_ms | 6 | 0 | 4.19965 | 11.008 | -9.42295 | 11.4019 | descriptive; small sample |
| 20261108T061516402290Z | clean | full | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | in-sample diagnostic | ate_rmse_m | 6 | 0 | -8.96842e-05 | 0.000227548 | -0.000421869 | -7.71677e-07 | descriptive; small sample |
| 20261108T061516402290Z | clean | full | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | in-sample diagnostic | rpe_translation_rmse_m_1s | 6 | 0 | -0.000351881 | 0.000360565 | -0.00073596 | -7.10447e-06 | descriptive; small sample |
| 20261108T061516402290Z | clean | full | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | in-sample diagnostic | rpe_rotation_rmse_deg_1s | 6 | 0 | -0.00453186 | 0.0124627 | -0.0173922 | 0.00966755 | descriptive; small sample |
| 20261108T061516402290Z | clean | full | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | in-sample diagnostic | tracking_mean_ms | 6 | 0 | 2.44867 | 0.221801 | 2.18366 | 2.65634 | descriptive; small sample |
| 20261108T061516402290Z | clean | full | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | in-sample diagnostic | tracking_median_ms | 6 | 0 | 2.45571 | 0.234623 | 2.15927 | 2.6413 | descriptive; small sample |
| 20261108T061516402290Z | clean | full | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | in-sample diagnostic | tracking_p95_ms | 6 | 0 | 2.34457 | 0.785431 | 2.14811 | 3.75067 | descriptive; small sample |
| 20261108T061516402290Z | clean | full | 81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba | in-sample diagnostic | tracking_p99_ms | 6 | 0 | 3.01663 | 1.69975 | 0.633186 | 4.18438 | descriptive; small sample |

## Research benchmark standards

There is no universal industry-wide SLAM pass/fail accuracy or FPS threshold. This project uses established TUM RGB-D ATE/RPE definitions and the original ORB-SLAM2 algorithms as its comparator. Current native results use explicitly labelled compiler-compatible ports. A comparator that did not execute has no measured accuracy or throughput.

- ATE: timestamp association within 20 ms, rigid SE(3) alignment, translation errors in metres; **no scale correction** for RGB-D.
- RPE: translation RMSE in metres and rotation RMSE in degrees over 1-second intervals, 10% interval tolerance, overlapping pairs. This is a stated TUM-style fixed-delta protocol, not an interchangeable comparison to papers with different RPE settings.
- Fixed-time RPE uses the standard SE(3) relative-pose equations with explicit timestamp pairing. Its implementation is cross-checked against evo on one-second-sampled unit cases; no silent switch to one-frame drift is made.
- Tracking FPS is 1000 / mean TrackRGBD milliseconds, not the mean of per-frame reciprocal times. Sequence wall FPS includes input I/O, configured replay pacing, asynchronous shutdown and mapping drain; initialization is separately recorded.
- Held-out contiguous test frames are the default. Full-sequence MoE runs include frames used for training and must be labelled in-sample diagnostics. A held-out subsequence must not be compared numerically with a paper's full-sequence result.
- An indoor recorded sequence with image-only corruption is a **synthetic-weather experiment**, not validation of outdoor or real-world weather robustness.

Authoritative references:
1. [TUM RGB-D evaluation tools and definitions](https://cvg.cit.tum.de/data/datasets/rgbd-dataset/tools)
2. [evo alignment and metric documentation](https://github.com/MichaelGrupp/evo/wiki/Metrics)
3. [ORB-SLAM2 paper, IEEE T-RO 2017](https://arxiv.org/abs/1610.06475)
4. [Original ORB-SLAM2 source](https://github.com/raulmur/ORB_SLAM2)

Published accuracy numbers are not copied into the measured-results table. No claim of matching or exceeding an industry standard can be made without a successful, protocol-matched SLAM run.

## Environment and source integrity

- Upstream commit: `f2e6f51cdc8d067655d90a78c06261378e07e8f3`.
- Verified unchanged upstream source files: 176. Verification uses the pinned upstream archive, not an accidentally inherited parent Git repository.
- CPU: INTEL(R) XEON(R) PLATINUM 8581C CPU @ 2.30GHz.
- Python: 3.13.11; PyTorch: 2.15.0+cpu; Python OpenCV: 5.0.0.
- Python ONNX Runtime: 1.31.1; native SDK configured: 1.23.2.
- Compiler: g++ (GCC) 16.2.0.
- CUDA available to PyTorch: False; GPU: none detected.
- Native C++ OpenCV and Pangolin versions must be taken from the build logs, not assumed to match the Python wheel versions.
- Native baseline build: OpenCV unavailable; Pangolin 0.9.1; Eigen 3.4.0.
- Native moe build: OpenCV unavailable; Pangolin 0.9.1; Eigen 3.4.0.
- The benchmark explicitly uses BGR decoding (`Camera.RGB: 0`) in both modes, matching training and image preparation; intrinsics, distortion, depth scaling and ORB settings are otherwise identical.
- Shared CPU/container timings are not isolated hardware measurements and must not be compared directly with other machines' latency.
- Native experiments use separately labelled compiler-compatible baseline/MoE copies, with the same allocator type correction in both. This is an algorithm-preserving port, not a byte-unmodified upstream executable. Original upstream source remains intact.
- Review `results/compiler_compatibility_baseline.patch` and `results/compiler_compatibility_moe.patch`. Actual run metadata records the source variant, executable hash, and compatibility manifest.
- The driver seeds OpenCV and DUtils from the recorded experiment seed. Asynchronous mapping/loop-closing scheduling is not guaranteed bitwise deterministic.

## Dataset preparation

- Real TUM sequence: `rgbd_dataset_freiburg1_xyz`; 792 associated RGB-D pairs.
- Conditions: clean, rain, snow, fog, low light/noise, motion blur, rain + low light.
- Original depth images and ground truth are copied/hardlinked without modification.
- Fixed seeds and all degradation parameters are recorded in `configs/experiment.yaml`.

## Actual neural training

- Actual execution: 2 epoch(s) on cpu.
- Chronologically disjoint source frames: 64 training and 64 validation.
- Seven deterministic condition variants are generated per selected source frame.
- Shared CNN, learned router, five independent expert heads; gradient-bearing Top-2 fusion loss plus router and ORB-repeatability expert supervision.
- Short runs are smoke validation, not evidence of convergence, robustness improvement, or generalization to real weather.
- Checkpoint SHA-256: `81170a8ea6a23793dd954871e8fe5e176d3cace935e63b04cfdabba9e1d2feba`.

| epoch | train_loss | validation_loss | train_router_loss | validation_router_loss | validation_router_top2_label_recall |
| --- | --- | --- | --- | --- | --- |
| 1 | 1.56022 | 1.40455 | 0.640382 | 0.581552 | 0.571429 |
| 2 | 1.10254 | 1.05135 | 0.509927 | 0.45152 | 0.584821 |

Router Top-2 label recall measures how many augmentation-supervised expert labels are among the two selected IDs. It is **not SLAM accuracy**.

## ONNX export and actual C++ inference

- PyTorch/ONNX confidence-map maximum absolute parity error: 5.36441803e-07.
- Parity input is a fixed-seed tensor; this checks export correctness, not image tracking quality.
- Merged encoder/router, separate encoder and router timing graphs, and five expert ONNX graphs are exported.
- C++ uses split encoder/router graphs to time both stages independently, with the same trained parameters. It invokes exactly two expert sessions per frame.
- CPU is explicitly requested by the current configuration; CUDA requests fail explicitly if that provider is not available.
- Actual standalone native runtime: OpenCV 4.11.0, ONNX Runtime 1.23.2, provider CPUExecutionProvider.
- Measurement context: This retained validation smoke run was collected while native dependency builds were active. Its resource-contended timings are not an isolated latency benchmark; later native sequence runs are separate measurements.

Native smoke test: 100 real C++ ONNX inferences on one actual TUM frame, repeated. This is **not a video-sequence or SLAM benchmark**. Cold start is included in the 'all iterations' row.

| sample | moe_mean_ms | moe_median_ms | moe_p90_ms | moe_p95_ms | moe_p99_ms | moe_max_ms |
| --- | --- | --- | --- | --- | --- | --- |
| all iterations | 6.55287 | 6.96527 | 9.96004 | 11.4718 | 12.6961 | 13.2303 |
| after first iteration | 6.48543 | 6.93929 | 9.81242 | 11.0881 | 12.5634 | 12.6907 |

Raw per-stage measurements and learned selected IDs/weights: `results/frame_logs/cpp_inference_smoke.csv`.

## Actual SLAM benchmark results

`blocked` means the required native executable could not be launched; it is not an observed tracking failure. Such rows have no ATE, RPE, SLAM FPS, or tracking-robustness measurement.

| run_id | mode | condition | split | evaluation_scope | status | ate_rmse_m | rpe_translation_rmse_m_1s | rpe_rotation_rmse_deg_1s | tracked_frames_percent | trajectory_coverage_percent |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 20261107T234035731856Z_baseline_clean_test | baseline | clean | test | held-out test | blocked | unavailable | unavailable | unavailable | unavailable | unavailable |
| 20261107T234035731856Z_baseline_fog_test | baseline | fog | test | held-out test | blocked | unavailable | unavailable | unavailable | unavailable | unavailable |
| 20261107T234035731856Z_baseline_low_light_test | baseline | low_light | test | held-out test | blocked | unavailable | unavailable | unavailable | unavailable | unavailable |
| 20261107T234035731856Z_baseline_motion_blur_test | baseline | motion_blur | test | held-out test | blocked | unavailable | unavailable | unavailable | unavailable | unavailable |
| 20261107T234035731856Z_baseline_rain_low_light_test | baseline | rain_low_light | test | held-out test | blocked | unavailable | unavailable | unavailable | unavailable | unavailable |
| 20261107T234035731856Z_baseline_rain_test | baseline | rain | test | held-out test | blocked | unavailable | unavailable | unavailable | unavailable | unavailable |
| 20261107T234035731856Z_moe_clean_test | moe | clean | test | held-out test | blocked | unavailable | unavailable | unavailable | unavailable | unavailable |
| 20261107T234035731856Z_moe_fog_test | moe | fog | test | held-out test | blocked | unavailable | unavailable | unavailable | unavailable | unavailable |
| 20261107T234035731856Z_moe_low_light_test | moe | low_light | test | held-out test | blocked | unavailable | unavailable | unavailable | unavailable | unavailable |
| 20261107T234035731856Z_moe_motion_blur_test | moe | motion_blur | test | held-out test | blocked | unavailable | unavailable | unavailable | unavailable | unavailable |
| 20261107T234035731856Z_moe_rain_low_light_test | moe | rain_low_light | test | held-out test | blocked | unavailable | unavailable | unavailable | unavailable | unavailable |
| 20261107T234035731856Z_moe_rain_test | moe | rain | test | held-out test | blocked | unavailable | unavailable | unavailable | unavailable | unavailable |
| 20261108T051338401641Z_baseline_clean_test | baseline | clean | test | held-out test | completed | 0.00618144 | 0.0107534 | 0.568799 | 100 | 100 |
| 20261108T051338401641Z_baseline_fog_test | baseline | fog | test | held-out test | completed | 0.00589117 | 0.0098955 | 0.543755 | 100 | 100 |
| 20261108T051338401641Z_baseline_low_light_test | baseline | low_light | test | held-out test | completed | 0.00610221 | 0.0108255 | 0.579394 | 100 | 100 |
| 20261108T051338401641Z_baseline_motion_blur_test | baseline | motion_blur | test | held-out test | completed | 0.00651158 | 0.0112517 | 0.602137 | 100 | 100 |
| 20261108T051338401641Z_baseline_rain_low_light_test | baseline | rain_low_light | test | held-out test | completed | 0.00615785 | 0.0104897 | 0.574248 | 100 | 100 |
| 20261108T051338401641Z_baseline_rain_test | baseline | rain | test | held-out test | completed | 0.00594671 | 0.0101316 | 0.565324 | 100 | 100 |
| 20261108T051338401641Z_moe_clean_test | moe | clean | test | held-out test | completed | 0.00590921 | 0.0105645 | 0.559283 | 100 | 100 |
| 20261108T051338401641Z_moe_fog_test | moe | fog | test | held-out test | completed | 0.00614898 | 0.0109732 | 0.600165 | 100 | 100 |
| 20261108T051338401641Z_moe_low_light_test | moe | low_light | test | held-out test | completed | 0.00685794 | 0.0118556 | 0.65008 | 100 | 100 |
| 20261108T051338401641Z_moe_motion_blur_test | moe | motion_blur | test | held-out test | completed | 0.00595299 | 0.00989759 | 0.56161 | 100 | 100 |
| 20261108T051338401641Z_moe_rain_low_light_test | moe | rain_low_light | test | held-out test | completed | 0.00636948 | 0.0112449 | 0.595477 | 100 | 100 |
| 20261108T051338401641Z_moe_rain_test | moe | rain | test | held-out test | completed | 0.00580338 | 0.0103144 | 0.590582 | 100 | 100 |
| 20261108T051525890526Z_baseline_clean_full | baseline | clean | full | full-sequence comparator | completed | 0.0102457 | 0.0164338 | 1.0263 | 100 | 99.7475 |
| 20261108T051525890526Z_moe_clean_full | moe | clean | full | in-sample diagnostic | completed | 0.0097333 | 0.0155585 | 1.01622 | 100 | 99.7475 |
| 20261108T060525035370Z_r01_baseline_clean_test | baseline | clean | test | held-out test | completed | 0.00602721 | 0.0103956 | 0.551086 | 100 | 100 |
| 20261108T060525035370Z_r01_baseline_fog_test | baseline | fog | test | held-out test | completed | 0.00561264 | 0.00982431 | 0.534574 | 100 | 100 |
| 20261108T060525035370Z_r01_baseline_low_light_test | baseline | low_light | test | held-out test | completed | 0.00639306 | 0.0108823 | 0.592708 | 100 | 100 |
| 20261108T060525035370Z_r01_baseline_motion_blur_test | baseline | motion_blur | test | held-out test | completed | 0.00664882 | 0.0110913 | 0.608867 | 100 | 100 |
| 20261108T060525035370Z_r01_baseline_rain_low_light_test | baseline | rain_low_light | test | held-out test | completed | 0.00633103 | 0.0111058 | 0.58953 | 100 | 100 |
| 20261108T060525035370Z_r01_baseline_rain_test | baseline | rain | test | held-out test | completed | 0.00598512 | 0.0100927 | 0.559604 | 100 | 100 |
| 20261108T060525035370Z_r01_moe_clean_test | moe | clean | test | held-out test | completed | 0.00592544 | 0.0103693 | 0.560399 | 100 | 100 |
| 20261108T060525035370Z_r01_moe_fog_test | moe | fog | test | held-out test | completed | 0.00604968 | 0.0105606 | 0.59862 | 100 | 100 |
| 20261108T060525035370Z_r01_moe_low_light_test | moe | low_light | test | held-out test | completed | 0.00694928 | 0.011944 | 0.65044 | 100 | 100 |
| 20261108T060525035370Z_r01_moe_motion_blur_test | moe | motion_blur | test | held-out test | completed | 0.00635454 | 0.0103725 | 0.58964 | 100 | 100 |
| 20261108T060525035370Z_r01_moe_rain_low_light_test | moe | rain_low_light | test | held-out test | completed | 0.00637835 | 0.0109176 | 0.586892 | 100 | 100 |
| 20261108T060525035370Z_r01_moe_rain_test | moe | rain | test | held-out test | completed | 0.00613197 | 0.0104793 | 0.583657 | 100 | 100 |
| 20261108T060525035370Z_r02_baseline_clean_test | baseline | clean | test | held-out test | completed | 0.00591211 | 0.0102928 | 0.534995 | 100 | 100 |
| 20261108T060525035370Z_r02_baseline_fog_test | baseline | fog | test | held-out test | completed | 0.00623768 | 0.010675 | 0.572939 | 100 | 100 |
| 20261108T060525035370Z_r02_baseline_low_light_test | baseline | low_light | test | held-out test | completed | 0.00655143 | 0.011318 | 0.605431 | 100 | 100 |
| 20261108T060525035370Z_r02_baseline_motion_blur_test | baseline | motion_blur | test | held-out test | completed | 0.00613238 | 0.0103062 | 0.568406 | 100 | 100 |
| 20261108T060525035370Z_r02_baseline_rain_low_light_test | baseline | rain_low_light | test | held-out test | completed | 0.00594386 | 0.0101615 | 0.575232 | 100 | 100 |
| 20261108T060525035370Z_r02_baseline_rain_test | baseline | rain | test | held-out test | completed | 0.00596996 | 0.0105286 | 0.565657 | 100 | 100 |
| 20261108T060525035370Z_r02_moe_clean_test | moe | clean | test | held-out test | completed | 0.00592559 | 0.0107154 | 0.549651 | 100 | 100 |
| 20261108T060525035370Z_r02_moe_fog_test | moe | fog | test | held-out test | completed | 0.00619013 | 0.0110027 | 0.585206 | 100 | 100 |
| 20261108T060525035370Z_r02_moe_low_light_test | moe | low_light | test | held-out test | completed | 0.00697409 | 0.0119845 | 0.643786 | 100 | 100 |
| 20261108T060525035370Z_r02_moe_motion_blur_test | moe | motion_blur | test | held-out test | completed | 0.00587219 | 0.0100874 | 0.575173 | 100 | 100 |
| 20261108T060525035370Z_r02_moe_rain_low_light_test | moe | rain_low_light | test | held-out test | completed | 0.00638086 | 0.0110717 | 0.590564 | 100 | 100 |
| 20261108T060525035370Z_r02_moe_rain_test | moe | rain | test | held-out test | completed | 0.00609071 | 0.0102885 | 0.582224 | 100 | 100 |
| 20261108T060525035370Z_r03_baseline_clean_test | baseline | clean | test | held-out test | completed | 0.00598936 | 0.0104154 | 0.55811 | 100 | 100 |
| 20261108T060525035370Z_r03_baseline_fog_test | baseline | fog | test | held-out test | completed | 0.0060628 | 0.0106139 | 0.573596 | 100 | 100 |
| 20261108T060525035370Z_r03_baseline_low_light_test | baseline | low_light | test | held-out test | completed | 0.00663856 | 0.0115451 | 0.612139 | 100 | 100 |
| 20261108T060525035370Z_r03_baseline_motion_blur_test | baseline | motion_blur | test | held-out test | completed | 0.00655474 | 0.0109463 | 0.594845 | 100 | 100 |
| 20261108T060525035370Z_r03_baseline_rain_low_light_test | baseline | rain_low_light | test | held-out test | completed | 0.00626171 | 0.0106243 | 0.582323 | 100 | 100 |
| 20261108T060525035370Z_r03_baseline_rain_test | baseline | rain | test | held-out test | completed | 0.00594161 | 0.00999664 | 0.55819 | 100 | 100 |
| 20261108T060525035370Z_r03_moe_clean_test | moe | clean | test | held-out test | completed | 0.00602514 | 0.0106949 | 0.546137 | 100 | 100 |
| 20261108T060525035370Z_r03_moe_fog_test | moe | fog | test | held-out test | completed | 0.00612991 | 0.0109013 | 0.603913 | 100 | 100 |
| 20261108T060525035370Z_r03_moe_low_light_test | moe | low_light | test | held-out test | completed | 0.0064591 | 0.0117575 | 0.627952 | 100 | 100 |
| 20261108T060525035370Z_r03_moe_motion_blur_test | moe | motion_blur | test | held-out test | completed | 0.0057399 | 0.00979494 | 0.556646 | 100 | 100 |
| 20261108T060525035370Z_r03_moe_rain_low_light_test | moe | rain_low_light | test | held-out test | completed | 0.00654616 | 0.0112624 | 0.612647 | 100 | 100 |
| 20261108T060525035370Z_r03_moe_rain_test | moe | rain | test | held-out test | completed | 0.0061803 | 0.011228 | 0.617668 | 100 | 100 |
| 20261108T060525035370Z_r04_baseline_clean_test | baseline | clean | test | held-out test | completed | 0.00588942 | 0.0103209 | 0.534998 | 100 | 100 |
| 20261108T060525035370Z_r04_baseline_fog_test | baseline | fog | test | held-out test | completed | 0.00549739 | 0.010055 | 0.529523 | 100 | 100 |
| 20261108T060525035370Z_r04_baseline_low_light_test | baseline | low_light | test | held-out test | completed | 0.00630372 | 0.0110637 | 0.575263 | 100 | 100 |
| 20261108T060525035370Z_r04_baseline_motion_blur_test | baseline | motion_blur | test | held-out test | completed | 0.00622219 | 0.0109055 | 0.591415 | 100 | 100 |
| 20261108T060525035370Z_r04_baseline_rain_low_light_test | baseline | rain_low_light | test | held-out test | completed | 0.00662857 | 0.0110675 | 0.588516 | 100 | 100 |
| 20261108T060525035370Z_r04_baseline_rain_test | baseline | rain | test | held-out test | completed | 0.0058726 | 0.0101482 | 0.546937 | 100 | 100 |
| 20261108T060525035370Z_r04_moe_clean_test | moe | clean | test | held-out test | completed | 0.0058691 | 0.0105411 | 0.557444 | 100 | 100 |
| 20261108T060525035370Z_r04_moe_fog_test | moe | fog | test | held-out test | completed | 0.00593606 | 0.0103089 | 0.577561 | 100 | 100 |
| 20261108T060525035370Z_r04_moe_low_light_test | moe | low_light | test | held-out test | completed | 0.00680524 | 0.0119708 | 0.665734 | 100 | 100 |
| 20261108T060525035370Z_r04_moe_motion_blur_test | moe | motion_blur | test | held-out test | completed | 0.00587783 | 0.0101261 | 0.560882 | 100 | 100 |
| 20261108T060525035370Z_r04_moe_rain_low_light_test | moe | rain_low_light | test | held-out test | completed | 0.00661449 | 0.0115311 | 0.618282 | 100 | 100 |
| 20261108T060525035370Z_r04_moe_rain_test | moe | rain | test | held-out test | completed | 0.00624483 | 0.010488 | 0.592915 | 100 | 100 |
| 20261108T060525035370Z_r05_baseline_clean_test | baseline | clean | test | held-out test | completed | 0.00626188 | 0.0110667 | 0.571811 | 100 | 100 |
| 20261108T060525035370Z_r05_baseline_fog_test | baseline | fog | test | held-out test | completed | 0.0061598 | 0.010231 | 0.54609 | 100 | 100 |
| 20261108T060525035370Z_r05_baseline_low_light_test | baseline | low_light | test | held-out test | completed | 0.00686238 | 0.0116889 | 0.625071 | 100 | 100 |
| 20261108T060525035370Z_r05_baseline_motion_blur_test | baseline | motion_blur | test | held-out test | completed | 0.00642271 | 0.0105909 | 0.58102 | 100 | 100 |
| 20261108T060525035370Z_r05_baseline_rain_low_light_test | baseline | rain_low_light | test | held-out test | completed | 0.00605673 | 0.0103537 | 0.57588 | 100 | 100 |
| 20261108T060525035370Z_r05_baseline_rain_test | baseline | rain | test | held-out test | completed | 0.00590522 | 0.00994818 | 0.559918 | 100 | 100 |
| 20261108T060525035370Z_r05_moe_clean_test | moe | clean | test | held-out test | completed | 0.00601344 | 0.0104566 | 0.57104 | 100 | 100 |
| 20261108T060525035370Z_r05_moe_fog_test | moe | fog | test | held-out test | completed | 0.00616341 | 0.0109136 | 0.61129 | 100 | 100 |
| 20261108T060525035370Z_r05_moe_low_light_test | moe | low_light | test | held-out test | completed | 0.00679404 | 0.011955 | 0.646186 | 100 | 100 |
| 20261108T060525035370Z_r05_moe_motion_blur_test | moe | motion_blur | test | held-out test | completed | 0.00587974 | 0.0100732 | 0.586492 | 100 | 100 |
| 20261108T060525035370Z_r05_moe_rain_low_light_test | moe | rain_low_light | test | held-out test | completed | 0.00635069 | 0.0108784 | 0.606083 | 100 | 100 |
| 20261108T060525035370Z_r05_moe_rain_test | moe | rain | test | held-out test | completed | 0.00600178 | 0.0105185 | 0.596745 | 100 | 100 |
| 20261108T060525035370Z_r06_baseline_clean_test | baseline | clean | test | held-out test | completed | 0.00651805 | 0.0113417 | 0.581321 | 100 | 100 |
| 20261108T060525035370Z_r06_baseline_fog_test | baseline | fog | test | held-out test | completed | 0.00599891 | 0.0103417 | 0.569419 | 100 | 100 |
| 20261108T060525035370Z_r06_baseline_low_light_test | baseline | low_light | test | held-out test | completed | 0.00642849 | 0.011667 | 0.618599 | 100 | 100 |
| 20261108T060525035370Z_r06_baseline_motion_blur_test | baseline | motion_blur | test | held-out test | completed | 0.00589743 | 0.0100109 | 0.553227 | 100 | 100 |
| 20261108T060525035370Z_r06_baseline_rain_low_light_test | baseline | rain_low_light | test | held-out test | completed | 0.00603286 | 0.0107615 | 0.577792 | 100 | 100 |
| 20261108T060525035370Z_r06_baseline_rain_test | baseline | rain | test | held-out test | completed | 0.00611283 | 0.0104675 | 0.561205 | 100 | 100 |
| 20261108T060525035370Z_r06_moe_clean_test | moe | clean | test | held-out test | completed | 0.00613819 | 0.0106258 | 0.558345 | 100 | 100 |
| 20261108T060525035370Z_r06_moe_fog_test | moe | fog | test | held-out test | completed | 0.00619575 | 0.0105644 | 0.595567 | 100 | 100 |
| 20261108T060525035370Z_r06_moe_low_light_test | moe | low_light | test | held-out test | completed | 0.00669404 | 0.0116258 | 0.626389 | 100 | 100 |
| 20261108T060525035370Z_r06_moe_motion_blur_test | moe | motion_blur | test | held-out test | completed | 0.00539642 | 0.00953397 | 0.547071 | 100 | 100 |
| 20261108T060525035370Z_r06_moe_rain_low_light_test | moe | rain_low_light | test | held-out test | completed | 0.00642134 | 0.0112382 | 0.596306 | 100 | 100 |
| 20261108T060525035370Z_r06_moe_rain_test | moe | rain | test | held-out test | completed | 0.0062742 | 0.0108639 | 0.592622 | 100 | 100 |
| 20261108T061516402290Z_r01_baseline_clean_full | baseline | clean | full | full-sequence comparator | completed | 0.00985144 | 0.0159111 | 1.01647 | 100 | 99.7475 |
| 20261108T061516402290Z_r01_moe_clean_full | moe | clean | full | in-sample diagnostic | completed | 0.0098476 | 0.0153783 | 1.02154 | 100 | 99.7475 |
| 20261108T061516402290Z_r02_baseline_clean_full | baseline | clean | full | full-sequence comparator | completed | 0.00957077 | 0.0153965 | 0.999881 | 100 | 99.7475 |
| 20261108T061516402290Z_r02_moe_clean_full | moe | clean | full | in-sample diagnostic | completed | 0.00947965 | 0.0151777 | 0.994984 | 100 | 99.7475 |
| 20261108T061516402290Z_r03_baseline_clean_full | baseline | clean | full | full-sequence comparator | completed | 0.00994191 | 0.0160268 | 1.00971 | 100 | 99.7475 |
| 20261108T061516402290Z_r03_moe_clean_full | moe | clean | full | in-sample diagnostic | completed | 0.00969585 | 0.0155418 | 1.02398 | 100 | 99.7475 |
| 20261108T061516402290Z_r04_baseline_clean_full | baseline | clean | full | full-sequence comparator | completed | 0.00978992 | 0.0155291 | 1.0214 | 100 | 99.7475 |
| 20261108T061516402290Z_r04_moe_clean_full | moe | clean | full | in-sample diagnostic | completed | 0.00970167 | 0.0155093 | 1.00477 | 100 | 99.7475 |
| 20261108T061516402290Z_r05_baseline_clean_full | baseline | clean | full | full-sequence comparator | completed | 0.00978536 | 0.015699 | 1.0176 | 100 | 99.7475 |
| 20261108T061516402290Z_r05_moe_clean_full | moe | clean | full | in-sample diagnostic | completed | 0.00978767 | 0.0157046 | 1.01343 | 100 | 99.7475 |
| 20261108T061516402290Z_r06_baseline_clean_full | baseline | clean | full | full-sequence comparator | completed | 0.0100008 | 0.0160426 | 1.0212 | 100 | 99.7475 |
| 20261108T061516402290Z_r06_moe_clean_full | moe | clean | full | in-sample diagnostic | completed | 0.00940309 | 0.0151035 | 1.00305 | 100 | 99.7475 |

### Tracking, recovery and feature counts

Map-point match counts are not geometric inlier counts; unavailable inlier flags are not invented.

| run_id | mode | condition | split | tracking_loss_events | successful_relocalizations | keypoints_mean | tracked_map_points_mean |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 20261107T234035731856Z_baseline_clean_test | baseline | clean | test | unavailable | unavailable | unavailable | unavailable |
| 20261107T234035731856Z_baseline_fog_test | baseline | fog | test | unavailable | unavailable | unavailable | unavailable |
| 20261107T234035731856Z_baseline_low_light_test | baseline | low_light | test | unavailable | unavailable | unavailable | unavailable |
| 20261107T234035731856Z_baseline_motion_blur_test | baseline | motion_blur | test | unavailable | unavailable | unavailable | unavailable |
| 20261107T234035731856Z_baseline_rain_low_light_test | baseline | rain_low_light | test | unavailable | unavailable | unavailable | unavailable |
| 20261107T234035731856Z_baseline_rain_test | baseline | rain | test | unavailable | unavailable | unavailable | unavailable |
| 20261107T234035731856Z_moe_clean_test | moe | clean | test | unavailable | unavailable | unavailable | unavailable |
| 20261107T234035731856Z_moe_fog_test | moe | fog | test | unavailable | unavailable | unavailable | unavailable |
| 20261107T234035731856Z_moe_low_light_test | moe | low_light | test | unavailable | unavailable | unavailable | unavailable |
| 20261107T234035731856Z_moe_motion_blur_test | moe | motion_blur | test | unavailable | unavailable | unavailable | unavailable |
| 20261107T234035731856Z_moe_rain_low_light_test | moe | rain_low_light | test | unavailable | unavailable | unavailable | unavailable |
| 20261107T234035731856Z_moe_rain_test | moe | rain | test | unavailable | unavailable | unavailable | unavailable |
| 20261108T051338401641Z_baseline_clean_test | baseline | clean | test | 0 | 0 | 1006.24 | 439.916 |
| 20261108T051338401641Z_baseline_fog_test | baseline | fog | test | 0 | 0 | 1005.24 | 416.378 |
| 20261108T051338401641Z_baseline_low_light_test | baseline | low_light | test | 0 | 0 | 1006.34 | 368.378 |
| 20261108T051338401641Z_baseline_motion_blur_test | baseline | motion_blur | test | 0 | 0 | 1004.84 | 430.445 |
| 20261108T051338401641Z_baseline_rain_low_light_test | baseline | rain_low_light | test | 0 | 0 | 1006.12 | 319.277 |
| 20261108T051338401641Z_baseline_rain_test | baseline | rain | test | 0 | 0 | 1007.01 | 354.782 |
| 20261108T051338401641Z_moe_clean_test | moe | clean | test | 0 | 0 | 1006.73 | 451.622 |
| 20261108T051338401641Z_moe_fog_test | moe | fog | test | 0 | 0 | 1004.71 | 445.437 |
| 20261108T051338401641Z_moe_low_light_test | moe | low_light | test | 0 | 0 | 1006.39 | 396.345 |
| 20261108T051338401641Z_moe_motion_blur_test | moe | motion_blur | test | 0 | 0 | 1003.82 | 464.924 |
| 20261108T051338401641Z_moe_rain_low_light_test | moe | rain_low_light | test | 0 | 0 | 1006.97 | 346.16 |
| 20261108T051338401641Z_moe_rain_test | moe | rain | test | 0 | 0 | 1006.33 | 399.798 |
| 20261108T051525890526Z_baseline_clean_full | baseline | clean | full | 0 | 0 | 1005.96 | 380.362 |
| 20261108T051525890526Z_moe_clean_full | moe | clean | full | 0 | 0 | 1005.79 | 392.167 |
| 20261108T060525035370Z_r01_baseline_clean_test | baseline | clean | test | 0 | 0 | 1006.16 | 428.95 |
| 20261108T060525035370Z_r01_baseline_fog_test | baseline | fog | test | 0 | 0 | 1005.21 | 426.504 |
| 20261108T060525035370Z_r01_baseline_low_light_test | baseline | low_light | test | 0 | 0 | 1006.26 | 370.311 |
| 20261108T060525035370Z_r01_baseline_motion_blur_test | baseline | motion_blur | test | 0 | 0 | 1004.74 | 454.992 |
| 20261108T060525035370Z_r01_baseline_rain_low_light_test | baseline | rain_low_light | test | 0 | 0 | 1006.06 | 315.387 |
| 20261108T060525035370Z_r01_baseline_rain_test | baseline | rain | test | 0 | 0 | 1007.17 | 348.782 |
| 20261108T060525035370Z_r01_moe_clean_test | moe | clean | test | 0 | 0 | 1006.63 | 448.714 |
| 20261108T060525035370Z_r01_moe_fog_test | moe | fog | test | 0 | 0 | 1004.7 | 432.42 |
| 20261108T060525035370Z_r01_moe_low_light_test | moe | low_light | test | 0 | 0 | 1006.41 | 395.202 |
| 20261108T060525035370Z_r01_moe_motion_blur_test | moe | motion_blur | test | 0 | 0 | 1003.8 | 468.546 |
| 20261108T060525035370Z_r01_moe_rain_low_light_test | moe | rain_low_light | test | 0 | 0 | 1006.76 | 360.025 |
| 20261108T060525035370Z_r01_moe_rain_test | moe | rain | test | 0 | 0 | 1006.43 | 395.555 |
| 20261108T060525035370Z_r02_baseline_clean_test | baseline | clean | test | 0 | 0 | 1006.1 | 432.756 |
| 20261108T060525035370Z_r02_baseline_fog_test | baseline | fog | test | 0 | 0 | 1005.34 | 415.017 |
| 20261108T060525035370Z_r02_baseline_low_light_test | baseline | low_light | test | 0 | 0 | 1006.23 | 368.202 |
| 20261108T060525035370Z_r02_baseline_motion_blur_test | baseline | motion_blur | test | 0 | 0 | 1004.66 | 461.723 |
| 20261108T060525035370Z_r02_baseline_rain_low_light_test | baseline | rain_low_light | test | 0 | 0 | 1006.12 | 319.597 |
| 20261108T060525035370Z_r02_baseline_rain_test | baseline | rain | test | 0 | 0 | 1007.03 | 348.983 |
| 20261108T060525035370Z_r02_moe_clean_test | moe | clean | test | 0 | 0 | 1006.66 | 445.689 |
| 20261108T060525035370Z_r02_moe_fog_test | moe | fog | test | 0 | 0 | 1004.72 | 449.891 |
| 20261108T060525035370Z_r02_moe_low_light_test | moe | low_light | test | 0 | 0 | 1006.38 | 391.866 |
| 20261108T060525035370Z_r02_moe_motion_blur_test | moe | motion_blur | test | 0 | 0 | 1004.17 | 462.866 |
| 20261108T060525035370Z_r02_moe_rain_low_light_test | moe | rain_low_light | test | 0 | 0 | 1006.84 | 367.151 |
| 20261108T060525035370Z_r02_moe_rain_test | moe | rain | test | 0 | 0 | 1006.39 | 402.588 |
| 20261108T060525035370Z_r03_baseline_clean_test | baseline | clean | test | 0 | 0 | 1006.29 | 437.076 |
| 20261108T060525035370Z_r03_baseline_fog_test | baseline | fog | test | 0 | 0 | 1005.25 | 408.151 |
| 20261108T060525035370Z_r03_baseline_low_light_test | baseline | low_light | test | 0 | 0 | 1006.24 | 372.874 |
| 20261108T060525035370Z_r03_baseline_motion_blur_test | baseline | motion_blur | test | 0 | 0 | 1004.68 | 455.563 |
| 20261108T060525035370Z_r03_baseline_rain_low_light_test | baseline | rain_low_light | test | 0 | 0 | 1006.03 | 321.235 |
| 20261108T060525035370Z_r03_baseline_rain_test | baseline | rain | test | 0 | 0 | 1007.11 | 351.521 |
| 20261108T060525035370Z_r03_moe_clean_test | moe | clean | test | 0 | 0 | 1006.74 | 444.966 |
| 20261108T060525035370Z_r03_moe_fog_test | moe | fog | test | 0 | 0 | 1004.75 | 435.311 |
| 20261108T060525035370Z_r03_moe_low_light_test | moe | low_light | test | 0 | 0 | 1006.18 | 394.076 |
| 20261108T060525035370Z_r03_moe_motion_blur_test | moe | motion_blur | test | 0 | 0 | 1004.09 | 465.866 |
| 20261108T060525035370Z_r03_moe_rain_low_light_test | moe | rain_low_light | test | 0 | 0 | 1006.76 | 360.336 |
| 20261108T060525035370Z_r03_moe_rain_test | moe | rain | test | 0 | 0 | 1006.28 | 397.294 |
| 20261108T060525035370Z_r04_baseline_clean_test | baseline | clean | test | 0 | 0 | 1006.38 | 432.639 |
| 20261108T060525035370Z_r04_baseline_fog_test | baseline | fog | test | 0 | 0 | 1005.32 | 405.874 |
| 20261108T060525035370Z_r04_baseline_low_light_test | baseline | low_light | test | 0 | 0 | 1006.13 | 365.63 |
| 20261108T060525035370Z_r04_baseline_motion_blur_test | baseline | motion_blur | test | 0 | 0 | 1004.63 | 437.739 |
| 20261108T060525035370Z_r04_baseline_rain_low_light_test | baseline | rain_low_light | test | 0 | 0 | 1006.22 | 318.866 |
| 20261108T060525035370Z_r04_baseline_rain_test | baseline | rain | test | 0 | 0 | 1007.14 | 347.185 |
| 20261108T060525035370Z_r04_moe_clean_test | moe | clean | test | 0 | 0 | 1006.94 | 450.008 |
| 20261108T060525035370Z_r04_moe_fog_test | moe | fog | test | 0 | 0 | 1004.4 | 444.16 |
| 20261108T060525035370Z_r04_moe_low_light_test | moe | low_light | test | 0 | 0 | 1006.29 | 401.42 |
| 20261108T060525035370Z_r04_moe_motion_blur_test | moe | motion_blur | test | 0 | 0 | 1004.02 | 462.622 |
| 20261108T060525035370Z_r04_moe_rain_low_light_test | moe | rain_low_light | test | 0 | 0 | 1006.8 | 368.992 |
| 20261108T060525035370Z_r04_moe_rain_test | moe | rain | test | 0 | 0 | 1006.42 | 401.202 |
| 20261108T060525035370Z_r05_baseline_clean_test | baseline | clean | test | 0 | 0 | 1006.11 | 433.151 |
| 20261108T060525035370Z_r05_baseline_fog_test | baseline | fog | test | 0 | 0 | 1005.39 | 416.067 |
| 20261108T060525035370Z_r05_baseline_low_light_test | baseline | low_light | test | 0 | 0 | 1006.31 | 372.286 |
| 20261108T060525035370Z_r05_baseline_motion_blur_test | baseline | motion_blur | test | 0 | 0 | 1004.71 | 455.412 |
| 20261108T060525035370Z_r05_baseline_rain_low_light_test | baseline | rain_low_light | test | 0 | 0 | 1006.13 | 310.765 |
| 20261108T060525035370Z_r05_baseline_rain_test | baseline | rain | test | 0 | 0 | 1007.01 | 330.756 |
| 20261108T060525035370Z_r05_moe_clean_test | moe | clean | test | 0 | 0 | 1006.79 | 456.303 |
| 20261108T060525035370Z_r05_moe_fog_test | moe | fog | test | 0 | 0 | 1004.74 | 463.908 |
| 20261108T060525035370Z_r05_moe_low_light_test | moe | low_light | test | 0 | 0 | 1006.34 | 389.798 |
| 20261108T060525035370Z_r05_moe_motion_blur_test | moe | motion_blur | test | 0 | 0 | 1004.09 | 462.042 |
| 20261108T060525035370Z_r05_moe_rain_low_light_test | moe | rain_low_light | test | 0 | 0 | 1006.76 | 363.513 |
| 20261108T060525035370Z_r05_moe_rain_test | moe | rain | test | 0 | 0 | 1006.49 | 399.798 |
| 20261108T060525035370Z_r06_baseline_clean_test | baseline | clean | test | 0 | 0 | 1006.15 | 434.983 |
| 20261108T060525035370Z_r06_baseline_fog_test | baseline | fog | test | 0 | 0 | 1005.11 | 419.681 |
| 20261108T060525035370Z_r06_baseline_low_light_test | baseline | low_light | test | 0 | 0 | 1006.18 | 370.378 |
| 20261108T060525035370Z_r06_baseline_motion_blur_test | baseline | motion_blur | test | 0 | 0 | 1004.81 | 463.05 |
| 20261108T060525035370Z_r06_baseline_rain_low_light_test | baseline | rain_low_light | test | 0 | 0 | 1006.08 | 317.395 |
| 20261108T060525035370Z_r06_baseline_rain_test | baseline | rain | test | 0 | 0 | 1007.25 | 353.941 |
| 20261108T060525035370Z_r06_moe_clean_test | moe | clean | test | 0 | 0 | 1006.81 | 446.613 |
| 20261108T060525035370Z_r06_moe_fog_test | moe | fog | test | 0 | 0 | 1004.56 | 449.58 |
| 20261108T060525035370Z_r06_moe_low_light_test | moe | low_light | test | 0 | 0 | 1006.26 | 392.79 |
| 20261108T060525035370Z_r06_moe_motion_blur_test | moe | motion_blur | test | 0 | 0 | 1004.03 | 469.235 |
| 20261108T060525035370Z_r06_moe_rain_low_light_test | moe | rain_low_light | test | 0 | 0 | 1006.92 | 347.748 |
| 20261108T060525035370Z_r06_moe_rain_test | moe | rain | test | 0 | 0 | 1006.34 | 387.294 |
| 20261108T061516402290Z_r01_baseline_clean_full | baseline | clean | full | 0 | 0 | 1006.04 | 377.902 |
| 20261108T061516402290Z_r01_moe_clean_full | moe | clean | full | 0 | 0 | 1005.73 | 388.976 |
| 20261108T061516402290Z_r02_baseline_clean_full | baseline | clean | full | 0 | 0 | 1006.01 | 382.734 |
| 20261108T061516402290Z_r02_moe_clean_full | moe | clean | full | 0 | 0 | 1005.81 | 393.773 |
| 20261108T061516402290Z_r03_baseline_clean_full | baseline | clean | full | 0 | 0 | 1006.06 | 386.729 |
| 20261108T061516402290Z_r03_moe_clean_full | moe | clean | full | 0 | 0 | 1005.76 | 388.896 |
| 20261108T061516402290Z_r04_baseline_clean_full | baseline | clean | full | 0 | 0 | 1006 | 383.355 |
| 20261108T061516402290Z_r04_moe_clean_full | moe | clean | full | 0 | 0 | 1005.8 | 388.808 |
| 20261108T061516402290Z_r05_baseline_clean_full | baseline | clean | full | 0 | 0 | 1006.05 | 372.205 |
| 20261108T061516402290Z_r05_moe_clean_full | moe | clean | full | 0 | 0 | 1005.74 | 386.208 |
| 20261108T061516402290Z_r06_baseline_clean_full | baseline | clean | full | 0 | 0 | 1005.97 | 377.521 |
| 20261108T061516402290Z_r06_moe_clean_full | moe | clean | full | 0 | 0 | 1005.81 | 393.961 |

### End-to-end tracking latency and memory

Times are milliseconds; peak RAM is MiB. These are TrackRGBD measurements, not standalone neural timings. Wall FPS includes pacing, I/O and shutdown.

| run_id | mode | condition | split | tracking_mean_ms | tracking_median_ms | tracking_p90_ms | tracking_p95_ms | tracking_p99_ms | tracking_max_ms | tracking_fps | wall_fps | peak_rss_mib |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 20261107T234035731856Z_baseline_clean_test | baseline | clean | test | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable |
| 20261107T234035731856Z_baseline_fog_test | baseline | fog | test | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable |
| 20261107T234035731856Z_baseline_low_light_test | baseline | low_light | test | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable |
| 20261107T234035731856Z_baseline_motion_blur_test | baseline | motion_blur | test | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable |
| 20261107T234035731856Z_baseline_rain_low_light_test | baseline | rain_low_light | test | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable |
| 20261107T234035731856Z_baseline_rain_test | baseline | rain | test | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable |
| 20261107T234035731856Z_moe_clean_test | moe | clean | test | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable |
| 20261107T234035731856Z_moe_fog_test | moe | fog | test | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable |
| 20261107T234035731856Z_moe_low_light_test | moe | low_light | test | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable |
| 20261107T234035731856Z_moe_motion_blur_test | moe | motion_blur | test | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable |
| 20261107T234035731856Z_moe_rain_low_light_test | moe | rain_low_light | test | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable |
| 20261107T234035731856Z_moe_rain_test | moe | rain | test | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable |
| 20261108T051338401641Z_baseline_clean_test | baseline | clean | test | 14.5441 | 14.0288 | 15.5631 | 16.6302 | 25.4303 | 31.8999 | 68.7562 | 12.9691 | 466.84 |
| 20261108T051338401641Z_baseline_fog_test | baseline | fog | test | 13.4428 | 12.6357 | 15.7301 | 18.6297 | 25.9723 | 30.9441 | 74.3891 | 28.4782 | 465.992 |
| 20261108T051338401641Z_baseline_low_light_test | baseline | low_light | test | 16.8069 | 16.324 | 19.7561 | 23.3222 | 27.515 | 37.893 | 59.4992 | 24.526 | 467.621 |
| 20261108T051338401641Z_baseline_motion_blur_test | baseline | motion_blur | test | 13.541 | 13.1794 | 15.7632 | 17.6113 | 19.3274 | 21.6803 | 73.8499 | 27.44 | 465.57 |
| 20261108T051338401641Z_baseline_rain_low_light_test | baseline | rain_low_light | test | 15.4217 | 15.0585 | 16.8508 | 19.2793 | 20.8506 | 25.6321 | 64.8436 | 26.137 | 466.477 |
| 20261108T051338401641Z_baseline_rain_test | baseline | rain | test | 14.3244 | 13.552 | 16.5972 | 19.4989 | 24.0914 | 39.5207 | 69.8111 | 25.6723 | 466 |
| 20261108T051338401641Z_moe_clean_test | moe | clean | test | 17.1549 | 16.329 | 18.8796 | 20.559 | 34.489 | 54.7062 | 58.2925 | 29.2505 | 496.922 |
| 20261108T051338401641Z_moe_fog_test | moe | fog | test | 15.7605 | 14.5614 | 18.6509 | 23.1173 | 30.2022 | 48.8006 | 63.4496 | 29.6158 | 492.188 |
| 20261108T051338401641Z_moe_low_light_test | moe | low_light | test | 18.6056 | 18.1197 | 20.3099 | 22.042 | 26.5645 | 36.4552 | 53.7471 | 29.4856 | 495.328 |
| 20261108T051338401641Z_moe_motion_blur_test | moe | motion_blur | test | 15.8646 | 15.0512 | 16.9929 | 18.7895 | 27.5905 | 64.3522 | 63.0333 | 29.636 | 497 |
| 20261108T051338401641Z_moe_rain_low_light_test | moe | rain_low_light | test | 18.3851 | 17.9322 | 19.5547 | 21.9368 | 27.4979 | 43.4961 | 54.3919 | 29.7211 | 493.777 |
| 20261108T051338401641Z_moe_rain_test | moe | rain | test | 16.5854 | 16.3856 | 17.4738 | 18.3191 | 27.8033 | 40.0558 | 60.2939 | 29.8114 | 498.199 |
| 20261108T051525890526Z_baseline_clean_full | baseline | clean | full | 15.423 | 15.1366 | 17.5137 | 19.3959 | 22.9395 | 31.1991 | 64.8382 | 25.895 | 529.703 |
| 20261108T051525890526Z_moe_clean_full | moe | clean | full | 17.8856 | 17.4435 | 19.8062 | 22.8389 | 28.7657 | 39.9551 | 55.911 | 29.4516 | 564.691 |
| 20261108T060525035370Z_r01_baseline_clean_test | baseline | clean | test | 13.9416 | 13.5987 | 15.1515 | 16.4889 | 20.4586 | 23.6699 | 71.7278 | 29.876 | 467.109 |
| 20261108T060525035370Z_r01_baseline_fog_test | baseline | fog | test | 12.4747 | 12.4069 | 13.3696 | 13.9882 | 16.1299 | 20.9237 | 80.1624 | 29.9384 | 465.852 |
| 20261108T060525035370Z_r01_baseline_low_light_test | baseline | low_light | test | 15.5195 | 15.1907 | 16.6524 | 18.484 | 23.3179 | 26.0194 | 64.4349 | 29.8623 | 467.266 |
| 20261108T060525035370Z_r01_baseline_motion_blur_test | baseline | motion_blur | test | 12.9443 | 12.7684 | 14.2734 | 14.7693 | 18.4211 | 19.098 | 77.2542 | 27.9705 | 467.23 |
| 20261108T060525035370Z_r01_baseline_rain_low_light_test | baseline | rain_low_light | test | 16.5783 | 15.3233 | 19.8351 | 20.8691 | 27.0628 | 70.799 | 60.3198 | 25.5885 | 465.277 |
| 20261108T060525035370Z_r01_baseline_rain_test | baseline | rain | test | 14.1443 | 13.4324 | 16.0513 | 18.0557 | 23.7997 | 31.5166 | 70.6998 | 26.6443 | 466.035 |
| 20261108T060525035370Z_r01_moe_clean_test | moe | clean | test | 16.8094 | 16.409 | 18.2187 | 19.4469 | 25.6331 | 28.2782 | 59.4904 | 13.1066 | 495.77 |
| 20261108T060525035370Z_r01_moe_fog_test | moe | fog | test | 14.686 | 14.6441 | 15.7567 | 17.3282 | 20.8625 | 21.8725 | 68.0922 | 28.5981 | 491.82 |
| 20261108T060525035370Z_r01_moe_low_light_test | moe | low_light | test | 18.9707 | 17.7751 | 21.821 | 24.8687 | 26.8331 | 51.3792 | 52.713 | 20.9457 | 494.961 |
| 20261108T060525035370Z_r01_moe_motion_blur_test | moe | motion_blur | test | 15.308 | 14.6443 | 16.7867 | 20.829 | 23.5965 | 25.3781 | 65.3252 | 29.9264 | 497.359 |
| 20261108T060525035370Z_r01_moe_rain_low_light_test | moe | rain_low_light | test | 19.124 | 18.0623 | 22.475 | 24.8813 | 31.1892 | 57.1703 | 52.2904 | 29.4504 | 495.395 |
| 20261108T060525035370Z_r01_moe_rain_test | moe | rain | test | 15.9197 | 15.626 | 17.4047 | 18.2299 | 21.5252 | 21.9803 | 62.8151 | 29.9061 | 498.012 |
| 20261108T060525035370Z_r02_baseline_clean_test | baseline | clean | test | 14.0053 | 13.7626 | 14.9047 | 15.8853 | 18.8446 | 24.7667 | 71.4013 | 29.8608 | 467.133 |
| 20261108T060525035370Z_r02_baseline_fog_test | baseline | fog | test | 12.5244 | 12.5578 | 13.498 | 14.0817 | 16.503 | 17.6421 | 79.8444 | 29.9481 | 464.902 |
| 20261108T060525035370Z_r02_baseline_low_light_test | baseline | low_light | test | 15.5371 | 15.3247 | 16.6601 | 17.3899 | 21.0795 | 27.3902 | 64.3621 | 29.8822 | 467.465 |
| 20261108T060525035370Z_r02_baseline_motion_blur_test | baseline | motion_blur | test | 12.9631 | 12.9043 | 13.8846 | 14.4684 | 16.744 | 20.1865 | 77.1421 | 29.9341 | 470.531 |
| 20261108T060525035370Z_r02_baseline_rain_low_light_test | baseline | rain_low_light | test | 15.4953 | 15.3138 | 16.8851 | 17.8348 | 20.0641 | 26.7831 | 64.5356 | 29.8685 | 465.328 |
| 20261108T060525035370Z_r02_baseline_rain_test | baseline | rain | test | 13.6293 | 13.4514 | 14.6943 | 16.2255 | 19.1046 | 23.1546 | 73.3715 | 29.9068 | 465.684 |
| 20261108T060525035370Z_r02_moe_clean_test | moe | clean | test | 16.2547 | 16.1176 | 17.2588 | 19.3118 | 22.9867 | 26.9559 | 61.5207 | 29.8256 | 495.012 |
| 20261108T060525035370Z_r02_moe_fog_test | moe | fog | test | 15.2346 | 14.7385 | 16.6006 | 19.0238 | 28.9198 | 32.1309 | 65.64 | 29.8246 | 492.789 |
| 20261108T060525035370Z_r02_moe_low_light_test | moe | low_light | test | 18.4509 | 17.6847 | 19.6984 | 22.7124 | 35.1108 | 53.19 | 54.1979 | 29.5266 | 495.102 |
| 20261108T060525035370Z_r02_moe_motion_blur_test | moe | motion_blur | test | 14.6831 | 14.4773 | 15.6851 | 16.4873 | 18.6493 | 25.1723 | 68.1055 | 29.9239 | 497.117 |
| 20261108T060525035370Z_r02_moe_rain_low_light_test | moe | rain_low_light | test | 17.8305 | 17.5181 | 19.2436 | 20.1536 | 24.337 | 27.0423 | 56.0838 | 29.8627 | 496.27 |
| 20261108T060525035370Z_r02_moe_rain_test | moe | rain | test | 16.459 | 15.7561 | 19.0605 | 20.9311 | 23.4664 | 26.4643 | 60.7572 | 29.8692 | 498.344 |
| 20261108T060525035370Z_r03_baseline_clean_test | baseline | clean | test | 14.5936 | 13.779 | 16.4985 | 20.4664 | 24.2358 | 40.1966 | 68.5232 | 29.6165 | 467.016 |
| 20261108T060525035370Z_r03_baseline_fog_test | baseline | fog | test | 12.2054 | 11.8939 | 13.1767 | 14.4351 | 20.5742 | 22.5223 | 81.9312 | 29.9421 | 464.984 |
| 20261108T060525035370Z_r03_baseline_low_light_test | baseline | low_light | test | 16.1735 | 15.5689 | 18.0965 | 20.1167 | 33.2084 | 37.0274 | 61.8295 | 29.6942 | 468.09 |
| 20261108T060525035370Z_r03_baseline_motion_blur_test | baseline | motion_blur | test | 13.4327 | 13.3037 | 14.698 | 15.6571 | 20.9685 | 23.1396 | 74.445 | 29.924 | 646.012 |
| 20261108T060525035370Z_r03_baseline_rain_low_light_test | baseline | rain_low_light | test | 16.6582 | 15.7855 | 19.2856 | 22.8295 | 31.6052 | 34.7876 | 60.0304 | 29.7146 | 646 |
| 20261108T060525035370Z_r03_baseline_rain_test | baseline | rain | test | 14.0103 | 13.3977 | 17.2727 | 19.3285 | 21.8333 | 24.213 | 71.3758 | 29.9296 | 466.191 |
| 20261108T060525035370Z_r03_moe_clean_test | moe | clean | test | 16.8297 | 16.0814 | 19.2178 | 21.2442 | 23.7076 | 56.1673 | 59.4189 | 29.4877 | 494.746 |
| 20261108T060525035370Z_r03_moe_fog_test | moe | fog | test | 14.8809 | 14.4544 | 16.3453 | 18.5525 | 25.4213 | 30.2586 | 67.2002 | 29.7075 | 491.172 |
| 20261108T060525035370Z_r03_moe_low_light_test | moe | low_light | test | 18.2811 | 17.3918 | 19.3047 | 20.8252 | 39.6329 | 55.3112 | 54.7014 | 29.5375 | 493.285 |
| 20261108T060525035370Z_r03_moe_motion_blur_test | moe | motion_blur | test | 15.7461 | 15.2214 | 17.6897 | 20.582 | 25.1697 | 29.4605 | 63.5077 | 29.9199 | 646 |
| 20261108T060525035370Z_r03_moe_rain_low_light_test | moe | rain_low_light | test | 18.6313 | 18.0212 | 20.5729 | 23.5246 | 28.2761 | 32.5736 | 53.6732 | 29.7348 | 646 |
| 20261108T060525035370Z_r03_moe_rain_test | moe | rain | test | 16.1859 | 15.8011 | 17.6418 | 18.6192 | 21.8771 | 42.5245 | 61.7821 | 29.822 | 498.199 |
| 20261108T060525035370Z_r04_baseline_clean_test | baseline | clean | test | 13.9826 | 13.6071 | 15.1313 | 16.8444 | 23.4902 | 24.7132 | 71.5173 | 29.8649 | 646.012 |
| 20261108T060525035370Z_r04_baseline_fog_test | baseline | fog | test | 13.7319 | 12.4469 | 15.5037 | 18.3901 | 46.0964 | 67.0964 | 72.8232 | 29.1579 | 646.012 |
| 20261108T060525035370Z_r04_baseline_low_light_test | baseline | low_light | test | 15.6818 | 15.4617 | 16.6635 | 18.1272 | 23.0572 | 27.4244 | 63.7681 | 29.8767 | 646.012 |
| 20261108T060525035370Z_r04_baseline_motion_blur_test | baseline | motion_blur | test | 13.6398 | 12.958 | 15.9617 | 18.124 | 23.2496 | 24.374 | 73.3147 | 29.8685 | 646.098 |
| 20261108T060525035370Z_r04_baseline_rain_low_light_test | baseline | rain_low_light | test | 15.4028 | 15.1108 | 16.4432 | 17.79 | 22.5847 | 32.4551 | 64.9233 | 29.8804 | 646.074 |
| 20261108T060525035370Z_r04_baseline_rain_test | baseline | rain | test | 14.1616 | 13.4575 | 16.3039 | 20.7456 | 24.4515 | 31.477 | 70.6137 | 29.894 | 646.012 |
| 20261108T060525035370Z_r04_moe_clean_test | moe | clean | test | 16.4599 | 16.124 | 17.7954 | 19.2103 | 21.6494 | 26.5181 | 60.7539 | 29.8288 | 646.012 |
| 20261108T060525035370Z_r04_moe_fog_test | moe | fog | test | 16.0224 | 15.4045 | 18.5507 | 19.5937 | 21.9053 | 55.8248 | 62.4125 | 29.6862 | 646.012 |
| 20261108T060525035370Z_r04_moe_low_light_test | moe | low_light | test | 18.5623 | 18.0086 | 21.2805 | 23.0388 | 25.8929 | 35.1154 | 53.8725 | 29.7832 | 646.012 |
| 20261108T060525035370Z_r04_moe_motion_blur_test | moe | motion_blur | test | 15.4172 | 14.832 | 17.0623 | 18.5746 | 25.1895 | 26.2731 | 64.8626 | 29.8537 | 646.086 |
| 20261108T060525035370Z_r04_moe_rain_low_light_test | moe | rain_low_light | test | 19.0187 | 18.2385 | 20.5493 | 23.0107 | 27.4987 | 66.1482 | 52.5799 | 29.5167 | 646.074 |
| 20261108T060525035370Z_r04_moe_rain_test | moe | rain | test | 17.8285 | 16.8725 | 21.6543 | 23.2179 | 30.3797 | 34.0766 | 56.0899 | 29.7449 | 646.012 |
| 20261108T060525035370Z_r05_baseline_clean_test | baseline | clean | test | 14.2294 | 13.7855 | 15.6505 | 17.1399 | 21.6745 | 27.9108 | 70.2772 | 29.8503 | 646.098 |
| 20261108T060525035370Z_r05_baseline_fog_test | baseline | fog | test | 12.5731 | 12.1089 | 13.8752 | 15.5487 | 19.5536 | 22.3842 | 79.535 | 29.951 | 646.098 |
| 20261108T060525035370Z_r05_baseline_low_light_test | baseline | low_light | test | 15.4713 | 15.1714 | 16.9744 | 19.328 | 21.7168 | 24.7956 | 64.636 | 29.9281 | 646.098 |
| 20261108T060525035370Z_r05_baseline_motion_blur_test | baseline | motion_blur | test | 13.0074 | 12.8192 | 14.1497 | 14.6953 | 18.4283 | 19.4548 | 76.8791 | 29.9407 | 646.098 |
| 20261108T060525035370Z_r05_baseline_rain_low_light_test | baseline | rain_low_light | test | 15.6459 | 15.3259 | 17.4266 | 20.4659 | 23.1788 | 25.8542 | 63.9145 | 29.9217 | 646.098 |
| 20261108T060525035370Z_r05_baseline_rain_test | baseline | rain | test | 13.2528 | 12.8677 | 14.9141 | 16.7612 | 19.8486 | 21.0651 | 75.456 | 29.9059 | 646.098 |
| 20261108T060525035370Z_r05_moe_clean_test | moe | clean | test | 17.0093 | 16.6251 | 18.5473 | 19.7139 | 22.3658 | 33.4602 | 58.7912 | 29.8234 | 646.098 |
| 20261108T060525035370Z_r05_moe_fog_test | moe | fog | test | 15.06 | 14.918 | 16.0664 | 17.195 | 21.8913 | 24.9813 | 66.4009 | 29.9022 | 646.098 |
| 20261108T060525035370Z_r05_moe_low_light_test | moe | low_light | test | 17.6391 | 17.1103 | 18.1629 | 19.256 | 30.7153 | 53.6026 | 56.6922 | 29.6455 | 646.168 |
| 20261108T060525035370Z_r05_moe_motion_blur_test | moe | motion_blur | test | 15.1038 | 14.9532 | 16.5659 | 17.5356 | 19.2235 | 22.6731 | 66.2084 | 29.9129 | 646.098 |
| 20261108T060525035370Z_r05_moe_rain_low_light_test | moe | rain_low_light | test | 19.0285 | 17.7026 | 22.872 | 24.428 | 41.0686 | 48.6377 | 52.5527 | 29.3725 | 646.098 |
| 20261108T060525035370Z_r05_moe_rain_test | moe | rain | test | 16.882 | 15.8709 | 19.2184 | 22.1032 | 41.9492 | 48.6602 | 59.2346 | 29.5494 | 646.098 |
| 20261108T060525035370Z_r06_baseline_clean_test | baseline | clean | test | 14.4762 | 14.0092 | 16.0168 | 19.4706 | 24.1045 | 25.4795 | 69.0791 | 15.5875 | 646.168 |
| 20261108T060525035370Z_r06_baseline_fog_test | baseline | fog | test | 13.6284 | 12.6886 | 14.6383 | 19.7448 | 28.4667 | 64.2676 | 73.3763 | 22.1543 | 646.168 |
| 20261108T060525035370Z_r06_baseline_low_light_test | baseline | low_light | test | 15.0761 | 14.9941 | 16.4421 | 17.7685 | 21.0252 | 23.12 | 66.33 | 29.9095 | 646.168 |
| 20261108T060525035370Z_r06_baseline_motion_blur_test | baseline | motion_blur | test | 14.1493 | 13.293 | 18.13 | 20.6886 | 23.3789 | 30.4288 | 70.6749 | 27.6781 | 692.488 |
| 20261108T060525035370Z_r06_baseline_rain_low_light_test | baseline | rain_low_light | test | 17.0969 | 15.5953 | 19.4977 | 26.0016 | 42.4397 | 47.2934 | 58.4901 | 26.6823 | 646.168 |
| 20261108T060525035370Z_r06_baseline_rain_test | baseline | rain | test | 14.0684 | 13.7555 | 15.1538 | 18.9093 | 19.7529 | 30.6263 | 71.0812 | 29.9048 | 692.422 |
| 20261108T060525035370Z_r06_moe_clean_test | moe | clean | test | 16.5036 | 15.8856 | 17.8593 | 19.0532 | 23.1846 | 51.1592 | 60.5928 | 29.6789 | 646.168 |
| 20261108T060525035370Z_r06_moe_fog_test | moe | fog | test | 15.1738 | 14.3599 | 17.0851 | 21.4871 | 25.5753 | 26.8647 | 65.9032 | 29.8173 | 646.168 |
| 20261108T060525035370Z_r06_moe_low_light_test | moe | low_light | test | 18.4653 | 17.5474 | 20.5973 | 22.3624 | 27.7483 | 57.309 | 54.1556 | 29.5707 | 646.168 |
| 20261108T060525035370Z_r06_moe_motion_blur_test | moe | motion_blur | test | 15.3841 | 14.9704 | 16.9527 | 18.4878 | 21.4 | 33.5341 | 65.0022 | 29.9138 | 692.488 |
| 20261108T060525035370Z_r06_moe_rain_low_light_test | moe | rain_low_light | test | 18.0901 | 17.7724 | 20.1579 | 20.7332 | 26.9229 | 29.6575 | 55.2788 | 29.8619 | 646.168 |
| 20261108T060525035370Z_r06_moe_rain_test | moe | rain | test | 16.4971 | 16.3618 | 18.1751 | 19.6273 | 20.8777 | 25.1158 | 60.6168 | 27.3098 | 646.168 |
| 20261108T061516402290Z_r01_baseline_clean_full | baseline | clean | full | 15.3174 | 14.8284 | 17.3259 | 19.8667 | 28.0899 | 47.5526 | 65.285 | 29.4356 | 529.844 |
| 20261108T061516402290Z_r01_moe_clean_full | moe | clean | full | 17.9813 | 17.5295 | 20.4158 | 23.7186 | 29.4732 | 36.871 | 55.6132 | 27.9894 | 566.691 |
| 20261108T061516402290Z_r02_baseline_clean_full | baseline | clean | full | 15.4673 | 14.9672 | 17.5781 | 20.3455 | 27.7936 | 35.8595 | 64.6524 | 29.518 | 534.375 |
| 20261108T061516402290Z_r02_moe_clean_full | moe | clean | full | 17.9576 | 17.5486 | 20.5057 | 22.5507 | 27.6767 | 42.0205 | 55.6867 | 29.4098 | 567.895 |
| 20261108T061516402290Z_r03_baseline_clean_full | baseline | clean | full | 15.5236 | 15.1232 | 17.6907 | 20.1038 | 26.8592 | 32.9386 | 64.4181 | 29.5667 | 536.707 |
| 20261108T061516402290Z_r03_moe_clean_full | moe | clean | full | 17.6127 | 17.1815 | 19.7553 | 22.4205 | 30.1972 | 47.8368 | 56.7772 | 29.4434 | 564.73 |
| 20261108T061516402290Z_r04_baseline_clean_full | baseline | clean | full | 15.2285 | 14.9181 | 16.8801 | 19.8071 | 25.2684 | 33.4329 | 65.6665 | 29.5504 | 535.879 |
| 20261108T061516402290Z_r04_moe_clean_full | moe | clean | full | 17.6355 | 17.2989 | 19.691 | 21.8981 | 27.9637 | 35.3564 | 56.7037 | 29.4443 | 565.141 |
| 20261108T061516402290Z_r05_baseline_clean_full | baseline | clean | full | 15.4283 | 14.9894 | 17.5544 | 19.7527 | 24.3823 | 32.1118 | 64.8158 | 29.5358 | 635.996 |
| 20261108T061516402290Z_r05_moe_clean_full | moe | clean | full | 17.7065 | 17.2496 | 20.0483 | 22.1251 | 28.639 | 49.4682 | 56.4763 | 29.4496 | 564.574 |
| 20261108T061516402290Z_r06_baseline_clean_full | baseline | clean | full | 15.1313 | 14.7185 | 17.1296 | 18.7844 | 25.9256 | 34.2105 | 66.0882 | 29.6095 | 530.227 |
| 20261108T061516402290Z_r06_moe_clean_full | moe | clean | full | 17.7801 | 17.2491 | 20.0626 | 22.4339 | 30.0377 | 45.1187 | 56.2427 | 29.3688 | 566.383 |

### Measured MoE stages and paired baseline differences

The tracking-time difference includes changes in downstream work and asynchronous scheduling; it is not identical to pure neural inference cost. Positive ATE reduction means lower error than the matching baseline; negative values mean worse error. Single-run differences are not statistical significance.

| run_id | condition | split | encoder_mean_ms | router_mean_ms | expert_0_mean_ms | expert_1_mean_ms | total_moe_mean_ms | orb_extraction_mean_ms | moe_overhead_mean_tracking_ms | ate_reduction_vs_baseline_percent |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 20261107T234035731856Z_moe_clean_test | clean | test | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable |
| 20261107T234035731856Z_moe_fog_test | fog | test | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable |
| 20261107T234035731856Z_moe_low_light_test | low_light | test | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable |
| 20261107T234035731856Z_moe_motion_blur_test | motion_blur | test | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable |
| 20261107T234035731856Z_moe_rain_low_light_test | rain_low_light | test | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable |
| 20261107T234035731856Z_moe_rain_test | rain | test | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable |
| 20261108T051338401641Z_moe_clean_test | clean | test | 1.1954 | 0.0409579 | 0.2354 | 0.227762 | 2.19229 | 7.88595 | 2.61074 | 4.404 |
| 20261108T051338401641Z_moe_fog_test | fog | test | 1.25178 | 0.0404524 | 0.239491 | 0.23491 | 1.98555 | 6.7495 | 2.31771 | -4.37617 |
| 20261108T051338401641Z_moe_low_light_test | low_light | test | 1.13045 | 0.0456624 | 0.241757 | 0.235036 | 1.87246 | 10.1629 | 1.79869 | -12.3846 |
| 20261108T051338401641Z_moe_motion_blur_test | motion_blur | test | 1.18572 | 0.0449757 | 0.233668 | 0.225547 | 1.94704 | 6.79287 | 2.32363 | 8.57847 |
| 20261108T051338401641Z_moe_rain_low_light_test | rain_low_light | test | 1.12008 | 0.0415268 | 0.23807 | 0.226084 | 1.82879 | 10.5799 | 2.96337 | -3.43681 |
| 20261108T051338401641Z_moe_rain_test | rain | test | 1.23803 | 0.0435661 | 0.24586 | 0.224728 | 1.94724 | 8.26315 | 2.26106 | 2.41022 |
| 20261108T051525890526Z_moe_clean_full | clean | full | 1.07296 | 0.0348328 | 0.236062 | 0.224743 | 1.86652 | 7.61472 | 2.46258 | 5.0014 |
| 20261108T060525035370Z_r01_moe_clean_test | clean | test | 1.14305 | 0.0393545 | 0.236691 | 0.228197 | 1.87783 | 7.93816 | 2.86783 | 1.68851 |
| 20261108T060525035370Z_r01_moe_fog_test | fog | test | 1.08677 | 0.0368899 | 0.227821 | 0.220581 | 1.77544 | 6.40293 | 2.21129 | -7.78676 |
| 20261108T060525035370Z_r01_moe_low_light_test | low_light | test | 1.14949 | 0.0451257 | 0.27478 | 0.233354 | 1.9737 | 10.226 | 3.45112 | -8.70044 |
| 20261108T060525035370Z_r01_moe_motion_blur_test | motion_blur | test | 1.11636 | 0.0359324 | 0.256708 | 0.236488 | 1.83156 | 6.60092 | 2.36376 | 4.42614 |
| 20261108T060525035370Z_r01_moe_rain_low_light_test | rain_low_light | test | 1.23508 | 0.0413785 | 0.253694 | 0.233328 | 2.0078 | 10.7822 | 2.54567 | -0.74734 |
| 20261108T060525035370Z_r01_moe_rain_test | rain | test | 1.05088 | 0.0363241 | 0.23512 | 0.217751 | 1.73122 | 8.13107 | 1.77541 | -2.45362 |
| 20261108T060525035370Z_r02_moe_clean_test | clean | test | 1.11583 | 0.0327876 | 0.225274 | 0.219156 | 1.81996 | 7.65457 | 2.24935 | -0.22803 |
| 20261108T060525035370Z_r02_moe_fog_test | fog | test | 1.11727 | 0.0414914 | 0.233947 | 0.239459 | 1.8813 | 6.37758 | 2.71025 | 0.762228 |
| 20261108T060525035370Z_r02_moe_low_light_test | low_light | test | 1.17708 | 0.0743239 | 0.241005 | 0.227 | 1.95781 | 9.93855 | 2.91382 | -6.45152 |
| 20261108T060525035370Z_r02_moe_motion_blur_test | motion_blur | test | 1.02566 | 0.0348936 | 0.228017 | 0.21569 | 1.69723 | 6.37896 | 1.72002 | 4.24302 |
| 20261108T060525035370Z_r02_moe_rain_low_light_test | rain_low_light | test | 1.02479 | 0.0360755 | 0.223254 | 0.219614 | 1.69664 | 10.2583 | 2.33514 | -7.35212 |
| 20261108T060525035370Z_r02_moe_rain_test | rain | test | 1.04652 | 0.0354611 | 0.22486 | 0.216914 | 1.70693 | 8.16663 | 2.82969 | -2.02253 |
| 20261108T060525035370Z_r03_moe_clean_test | clean | test | 1.2307 | 0.0385839 | 0.235621 | 0.225188 | 1.98233 | 7.97339 | 2.23606 | -0.59734 |
| 20261108T060525035370Z_r03_moe_fog_test | fog | test | 1.11221 | 0.0394221 | 0.233741 | 0.229315 | 1.83759 | 6.54087 | 2.67554 | -1.10698 |
| 20261108T060525035370Z_r03_moe_low_light_test | low_light | test | 1.26838 | 0.0394072 | 0.238678 | 0.228782 | 2.01003 | 10.0613 | 2.10757 | 2.70333 |
| 20261108T060525035370Z_r03_moe_motion_blur_test | motion_blur | test | 1.1501 | 0.0331509 | 0.247731 | 0.224784 | 1.86777 | 6.83484 | 2.31339 | 12.4314 |
| 20261108T060525035370Z_r03_moe_rain_low_light_test | rain_low_light | test | 1.09295 | 0.0384674 | 0.227911 | 0.21919 | 1.78531 | 10.772 | 1.97306 | -4.54277 |
| 20261108T060525035370Z_r03_moe_rain_test | rain | test | 1.15786 | 0.0383488 | 0.241909 | 0.223159 | 1.85493 | 8.18706 | 2.17559 | -4.01722 |
| 20261108T060525035370Z_r04_moe_clean_test | clean | test | 1.07239 | 0.0360229 | 0.231456 | 0.222376 | 1.78548 | 7.7479 | 2.47722 | 0.344879 |
| 20261108T060525035370Z_r04_moe_fog_test | fog | test | 1.25938 | 0.0414383 | 0.251317 | 0.254119 | 2.04487 | 6.70177 | 2.29055 | -7.97972 |
| 20261108T060525035370Z_r04_moe_low_light_test | low_light | test | 1.07761 | 0.0378648 | 0.238693 | 0.233435 | 1.81897 | 10.2015 | 2.88052 | -7.95581 |
| 20261108T060525035370Z_r04_moe_motion_blur_test | motion_blur | test | 1.07359 | 0.0395838 | 0.256422 | 0.243963 | 1.81403 | 6.62628 | 1.77736 | 5.53448 |
| 20261108T060525035370Z_r04_moe_rain_low_light_test | rain_low_light | test | 1.25264 | 0.0429168 | 0.248093 | 0.245207 | 2.02499 | 10.7363 | 3.61589 | 0.21233 |
| 20261108T060525035370Z_r04_moe_rain_test | rain | test | 1.18717 | 0.0388566 | 0.248865 | 0.242864 | 1.93596 | 8.92974 | 3.66696 | -6.33836 |
| 20261108T060525035370Z_r05_moe_clean_test | clean | test | 1.19741 | 0.0426748 | 0.243398 | 0.232185 | 1.94774 | 7.91002 | 2.77997 | 3.96745 |
| 20261108T060525035370Z_r05_moe_fog_test | fog | test | 1.09148 | 0.0344076 | 0.232263 | 0.232625 | 1.81646 | 6.27986 | 2.48696 | -0.0586494 |
| 20261108T060525035370Z_r05_moe_low_light_test | low_light | test | 1.14654 | 0.0406272 | 0.237304 | 0.226679 | 1.85714 | 9.58359 | 2.16786 | 0.995928 |
| 20261108T060525035370Z_r05_moe_motion_blur_test | motion_blur | test | 1.08074 | 0.0337126 | 0.266372 | 0.215463 | 1.77101 | 6.55305 | 2.09638 | 8.45391 |
| 20261108T060525035370Z_r05_moe_rain_low_light_test | rain_low_light | test | 1.17129 | 0.0411059 | 0.255196 | 0.254398 | 1.95313 | 10.8515 | 3.38264 | -4.85349 |
| 20261108T060525035370Z_r05_moe_rain_test | rain | test | 1.1967 | 0.0408833 | 0.241351 | 0.239067 | 1.989 | 8.22223 | 3.62926 | -1.63522 |
| 20261108T060525035370Z_r06_moe_clean_test | clean | test | 1.18888 | 0.041328 | 0.241523 | 0.226594 | 2.01239 | 7.67594 | 2.02746 | 5.82776 |
| 20261108T060525035370Z_r06_moe_fog_test | fog | test | 1.16004 | 0.0373886 | 0.244423 | 0.23204 | 1.87148 | 6.40759 | 1.5454 | -3.28121 |
| 20261108T060525035370Z_r06_moe_low_light_test | low_light | test | 1.1864 | 0.0426527 | 0.23311 | 0.23854 | 1.91245 | 10.0526 | 3.38917 | -4.13071 |
| 20261108T060525035370Z_r06_moe_motion_blur_test | motion_blur | test | 1.09799 | 0.0341583 | 0.241679 | 0.226059 | 1.83352 | 6.64136 | 1.23478 | 8.49543 |
| 20261108T060525035370Z_r06_moe_rain_low_light_test | rain_low_light | test | 1.08304 | 0.0372406 | 0.233259 | 0.223622 | 1.78394 | 10.4736 | 0.9932 | -6.43943 |
| 20261108T060525035370Z_r06_moe_rain_test | rain | test | 1.1197 | 0.0381509 | 0.23956 | 0.226352 | 1.81922 | 8.39169 | 2.42865 | -2.63975 |
| 20261108T061516402290Z_r01_moe_clean_full | clean | full | 1.12009 | 0.0392323 | 0.236737 | 0.22634 | 1.91679 | 7.71451 | 2.6639 | 0.0390324 |
| 20261108T061516402290Z_r02_moe_clean_full | clean | full | 1.10488 | 0.0379951 | 0.242666 | 0.223139 | 1.85875 | 7.64403 | 2.49028 | 0.951998 |
| 20261108T061516402290Z_r03_moe_clean_full | clean | full | 1.11095 | 0.0364801 | 0.233547 | 0.230982 | 1.82272 | 7.571 | 2.08911 | 2.47496 |
| 20261108T061516402290Z_r04_moe_clean_full | clean | full | 1.10735 | 0.0365256 | 0.234733 | 0.224892 | 1.8285 | 7.51521 | 2.40707 | 0.901488 |
| 20261108T061516402290Z_r05_moe_clean_full | clean | full | 1.12092 | 0.0369204 | 0.232679 | 0.222646 | 1.82768 | 7.56259 | 2.2782 | -0.0235239 |
| 20261108T061516402290Z_r06_moe_clean_full | clean | full | 1.12493 | 0.038999 | 0.237773 | 0.228504 | 1.85445 | 7.64887 | 2.64878 | 5.97632 |

### Actual expert selection

Expert-time columns above refer to selected rank 0/1, not fixed expert IDs. This table counts unordered selected pairs; mean sparse fusion weights are zero for experts not selected on a frame. Selection diversity alone does not establish expert specialization.

| run_id | condition | split | routing_unique_pairs | routing_dominant_pair | routing_dominant_pair_percent | expert_0_mean_weight | expert_1_mean_weight | expert_2_mean_weight | expert_3_mean_weight | expert_4_mean_weight |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 20261107T234035731856Z_moe_clean_test | clean | test | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable |
| 20261107T234035731856Z_moe_fog_test | fog | test | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable |
| 20261107T234035731856Z_moe_low_light_test | low_light | test | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable |
| 20261107T234035731856Z_moe_motion_blur_test | motion_blur | test | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable |
| 20261107T234035731856Z_moe_rain_low_light_test | rain_low_light | test | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable |
| 20261107T234035731856Z_moe_rain_test | rain | test | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable |
| 20261108T051338401641Z_moe_clean_test | clean | test | 1 | 1+3 | 100 | 0 | 0.552525 | 0 | 0.447475 | 0 |
| 20261108T051338401641Z_moe_fog_test | fog | test | 2 | 1+2 | 68.0672 | 0 | 0.586147 | 0.285988 | 0.127865 | 0 |
| 20261108T051338401641Z_moe_low_light_test | low_light | test | 1 | 1+3 | 100 | 0 | 0.547035 | 0 | 0.452965 | 0 |
| 20261108T051338401641Z_moe_motion_blur_test | motion_blur | test | 1 | 1+3 | 100 | 0 | 0.554998 | 0 | 0.445002 | 0 |
| 20261108T051338401641Z_moe_rain_low_light_test | rain_low_light | test | 1 | 1+3 | 100 | 0 | 0.545587 | 0 | 0.454413 | 0 |
| 20261108T051338401641Z_moe_rain_test | rain | test | 1 | 1+3 | 100 | 0 | 0.552265 | 0 | 0.447735 | 0 |
| 20261108T051525890526Z_moe_clean_full | clean | full | 1 | 1+3 | 100 | 0 | 0.5467 | 0 | 0.4533 | 0 |
| 20261108T060525035370Z_r01_moe_clean_test | clean | test | 1 | 1+3 | 100 | 0 | 0.552525 | 0 | 0.447475 | 0 |
| 20261108T060525035370Z_r01_moe_fog_test | fog | test | 2 | 1+2 | 68.0672 | 0 | 0.586147 | 0.285988 | 0.127865 | 0 |
| 20261108T060525035370Z_r01_moe_low_light_test | low_light | test | 1 | 1+3 | 100 | 0 | 0.547035 | 0 | 0.452965 | 0 |
| 20261108T060525035370Z_r01_moe_motion_blur_test | motion_blur | test | 1 | 1+3 | 100 | 0 | 0.554998 | 0 | 0.445002 | 0 |
| 20261108T060525035370Z_r01_moe_rain_low_light_test | rain_low_light | test | 1 | 1+3 | 100 | 0 | 0.545587 | 0 | 0.454413 | 0 |
| 20261108T060525035370Z_r01_moe_rain_test | rain | test | 1 | 1+3 | 100 | 0 | 0.552265 | 0 | 0.447735 | 0 |
| 20261108T060525035370Z_r02_moe_clean_test | clean | test | 1 | 1+3 | 100 | 0 | 0.552525 | 0 | 0.447475 | 0 |
| 20261108T060525035370Z_r02_moe_fog_test | fog | test | 2 | 1+2 | 68.0672 | 0 | 0.586147 | 0.285988 | 0.127865 | 0 |
| 20261108T060525035370Z_r02_moe_low_light_test | low_light | test | 1 | 1+3 | 100 | 0 | 0.547035 | 0 | 0.452965 | 0 |
| 20261108T060525035370Z_r02_moe_motion_blur_test | motion_blur | test | 1 | 1+3 | 100 | 0 | 0.554998 | 0 | 0.445002 | 0 |
| 20261108T060525035370Z_r02_moe_rain_low_light_test | rain_low_light | test | 1 | 1+3 | 100 | 0 | 0.545587 | 0 | 0.454413 | 0 |
| 20261108T060525035370Z_r02_moe_rain_test | rain | test | 1 | 1+3 | 100 | 0 | 0.552265 | 0 | 0.447735 | 0 |
| 20261108T060525035370Z_r03_moe_clean_test | clean | test | 1 | 1+3 | 100 | 0 | 0.552525 | 0 | 0.447475 | 0 |
| 20261108T060525035370Z_r03_moe_fog_test | fog | test | 2 | 1+2 | 68.0672 | 0 | 0.586147 | 0.285988 | 0.127865 | 0 |
| 20261108T060525035370Z_r03_moe_low_light_test | low_light | test | 1 | 1+3 | 100 | 0 | 0.547035 | 0 | 0.452965 | 0 |
| 20261108T060525035370Z_r03_moe_motion_blur_test | motion_blur | test | 1 | 1+3 | 100 | 0 | 0.554998 | 0 | 0.445002 | 0 |
| 20261108T060525035370Z_r03_moe_rain_low_light_test | rain_low_light | test | 1 | 1+3 | 100 | 0 | 0.545587 | 0 | 0.454413 | 0 |
| 20261108T060525035370Z_r03_moe_rain_test | rain | test | 1 | 1+3 | 100 | 0 | 0.552265 | 0 | 0.447735 | 0 |
| 20261108T060525035370Z_r04_moe_clean_test | clean | test | 1 | 1+3 | 100 | 0 | 0.552525 | 0 | 0.447475 | 0 |
| 20261108T060525035370Z_r04_moe_fog_test | fog | test | 2 | 1+2 | 68.0672 | 0 | 0.586147 | 0.285988 | 0.127865 | 0 |
| 20261108T060525035370Z_r04_moe_low_light_test | low_light | test | 1 | 1+3 | 100 | 0 | 0.547035 | 0 | 0.452965 | 0 |
| 20261108T060525035370Z_r04_moe_motion_blur_test | motion_blur | test | 1 | 1+3 | 100 | 0 | 0.554998 | 0 | 0.445002 | 0 |
| 20261108T060525035370Z_r04_moe_rain_low_light_test | rain_low_light | test | 1 | 1+3 | 100 | 0 | 0.545587 | 0 | 0.454413 | 0 |
| 20261108T060525035370Z_r04_moe_rain_test | rain | test | 1 | 1+3 | 100 | 0 | 0.552265 | 0 | 0.447735 | 0 |
| 20261108T060525035370Z_r05_moe_clean_test | clean | test | 1 | 1+3 | 100 | 0 | 0.552525 | 0 | 0.447475 | 0 |
| 20261108T060525035370Z_r05_moe_fog_test | fog | test | 2 | 1+2 | 68.0672 | 0 | 0.586147 | 0.285988 | 0.127865 | 0 |
| 20261108T060525035370Z_r05_moe_low_light_test | low_light | test | 1 | 1+3 | 100 | 0 | 0.547035 | 0 | 0.452965 | 0 |
| 20261108T060525035370Z_r05_moe_motion_blur_test | motion_blur | test | 1 | 1+3 | 100 | 0 | 0.554998 | 0 | 0.445002 | 0 |
| 20261108T060525035370Z_r05_moe_rain_low_light_test | rain_low_light | test | 1 | 1+3 | 100 | 0 | 0.545587 | 0 | 0.454413 | 0 |
| 20261108T060525035370Z_r05_moe_rain_test | rain | test | 1 | 1+3 | 100 | 0 | 0.552265 | 0 | 0.447735 | 0 |
| 20261108T060525035370Z_r06_moe_clean_test | clean | test | 1 | 1+3 | 100 | 0 | 0.552525 | 0 | 0.447475 | 0 |
| 20261108T060525035370Z_r06_moe_fog_test | fog | test | 2 | 1+2 | 68.0672 | 0 | 0.586147 | 0.285988 | 0.127865 | 0 |
| 20261108T060525035370Z_r06_moe_low_light_test | low_light | test | 1 | 1+3 | 100 | 0 | 0.547035 | 0 | 0.452965 | 0 |
| 20261108T060525035370Z_r06_moe_motion_blur_test | motion_blur | test | 1 | 1+3 | 100 | 0 | 0.554998 | 0 | 0.445002 | 0 |
| 20261108T060525035370Z_r06_moe_rain_low_light_test | rain_low_light | test | 1 | 1+3 | 100 | 0 | 0.545587 | 0 | 0.454413 | 0 |
| 20261108T060525035370Z_r06_moe_rain_test | rain | test | 1 | 1+3 | 100 | 0 | 0.552265 | 0 | 0.447735 | 0 |
| 20261108T061516402290Z_r01_moe_clean_full | clean | full | 1 | 1+3 | 100 | 0 | 0.5467 | 0 | 0.4533 | 0 |
| 20261108T061516402290Z_r02_moe_clean_full | clean | full | 1 | 1+3 | 100 | 0 | 0.5467 | 0 | 0.4533 | 0 |
| 20261108T061516402290Z_r03_moe_clean_full | clean | full | 1 | 1+3 | 100 | 0 | 0.5467 | 0 | 0.4533 | 0 |
| 20261108T061516402290Z_r04_moe_clean_full | clean | full | 1 | 1+3 | 100 | 0 | 0.5467 | 0 | 0.4533 | 0 |
| 20261108T061516402290Z_r05_moe_clean_full | clean | full | 1 | 1+3 | 100 | 0 | 0.5467 | 0 | 0.4533 | 0 |
| 20261108T061516402290Z_r06_moe_clean_full | clean | full | 1 | 1+3 | 100 | 0 | 0.5467 | 0 | 0.4533 | 0 |

## Failures, incomplete work and limitations

### Latest baseline native-build diagnostic

```text
                 from /home/runner/workspace/weather-adaptive-orbslam/ORB_SLAM2/include/Tracking.h:28,
                 from /home/runner/workspace/weather-adaptive-orbslam/ORB_SLAM2/src/Tracking.cc:22:
/home/runner/workspace/generated-artifacts/dependencies/opencv3/include/opencv/cv.h:65:10: fatal error: opencv2/photo/photo_c.h: No such file or directory
   65 | #include "opencv2/photo/photo_c.h"
      |          ^~~~~~~~~~~~~~~~~~~~~~~~~
compilation terminated.
In file included from /home/runner/workspace/weather-adaptive-orbslam/ORB_SLAM2/include/ORBextractor.h:26,
                 from /home/runner/workspace/weather-adaptive-orbslam/ORB_SLAM2/include/KeyFrame.h:28,
                 from /home/runner/workspace/weather-adaptive-orbslam/ORB_SLAM2/include/MapPoint.h:24,
                 from /home/runner/workspace/weather-adaptive-orbslam/ORB_SLAM2/include/FrameDrawer.h:25,
                 from /home/runner/workspace/weather-adaptive-orbslam/ORB_SLAM2/include/Viewer.h:25,
                 from /home/runner/workspace/weather-adaptive-orbslam/ORB_SLAM2/include/Tracking.h:28,
                 from /home/runner/workspace/weather-adaptive-orbslam/ORB_SLAM2/include/System.h:29,
                 from /home/runner/workspace/weather-adaptive-orbslam/ORB_SLAM2/src/System.cc:23:
/home/runner/workspace/generated-artifacts/dependencies/opencv3/include/opencv/cv.h:65:10: fatal error: opencv2/photo/photo_c.h: No such file or directory
   65 | #include "opencv2/photo/photo_c.h"
      |          ^~~~~~~~~~~~~~~~~~~~~~~~~
compilation terminated.
make[3]: *** [CMakeFiles/ORB_SLAM2.dir/build.make:79: CMakeFiles/ORB_SLAM2.dir/src/System.cc.o] Error 1
make[3]: *** Waiting for unfinished jobs....
make[3]: *** [CMakeFiles/ORB_SLAM2.dir/build.make:93: CMakeFiles/ORB_SLAM2.dir/src/Tracking.cc.o] Error 1
make[2]: *** [CMakeFiles/Makefile2:105: CMakeFiles/ORB_SLAM2.dir/all] Error 2
make[1]: *** [CMakeFiles/Makefile2:112: CMakeFiles/ORB_SLAM2.dir/rule] Error 2
make: *** [Makefile:124: ORB_SLAM2] Error 2
```

### User-approved compiler-compatible baseline build

```text
   62 |     typedef Eigen::Map<Matrix<double, D, D>, Matrix<double,D,D>::Flags & AlignedBit ? Aligned : Unaligned >  HessianBlockType;
      |                                                                  ~~~~~~^~~~~~~~~~~~
/nix/store/gbqqdl9r1xvcydlaaybhr4mfk8qkqivn-eigen-3.4.0-unstable-2022-05-19/include/eigen3/Eigen/src/Core/util/Constants.h:167:37: note: declared here
  167 | EIGEN_DEPRECATED const unsigned int AlignedBit = 0x80;
      |                                     ^~~~~~~~~~
/home/runner/workspace/weather-adaptive-orbslam/ORB_SLAM2_baseline_compat/Thirdparty/g2o/g2o/types/../core/base_binary_edge.h: In instantiation of ‘class g2o::BaseBinaryEdge<2, Eigen::Matrix<double, 2, 1>, g2o::VertexSBAPointXYZ, g2o::VertexSE3Expmap>’:
/home/runner/workspace/weather-adaptive-orbslam/ORB_SLAM2_baseline_compat/Thirdparty/g2o/g2o/types/types_six_dof_expmap.h:80:35:   required from here
   80 | class  EdgeSE3ProjectXYZ: public  BaseBinaryEdge<2, Vector2d, VertexSBAPointXYZ, VertexSE3Expmap>{
      |                                   ^~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
/home/runner/workspace/weather-adaptive-orbslam/ORB_SLAM2_baseline_compat/Thirdparty/g2o/g2o/types/../core/base_binary_edge.h:59:80: warning: ‘Eigen::AlignedBit’ is deprecated [-Wdeprecated-declarations]
   59 |       typedef Eigen::Map<Matrix<double, Di, Dj>, Matrix<double, Di, Dj>::Flags & AlignedBit ? Aligned : Unaligned > HessianBlockType;
      |                                                                          ~~~~~~^~~~~~~~~~~~
/nix/store/gbqqdl9r1xvcydlaaybhr4mfk8qkqivn-eigen-3.4.0-unstable-2022-05-19/include/eigen3/Eigen/src/Core/util/Constants.h:167:37: note: declared here
  167 | EIGEN_DEPRECATED const unsigned int AlignedBit = 0x80;
      |                                     ^~~~~~~~~~
/home/runner/workspace/weather-adaptive-orbslam/ORB_SLAM2_baseline_compat/Thirdparty/g2o/g2o/types/../core/base_binary_edge.h:60:80: warning: ‘Eigen::AlignedBit’ is deprecated [-Wdeprecated-declarations]
   60 |       typedef Eigen::Map<Matrix<double, Dj, Di>, Matrix<double, Dj, Di>::Flags & AlignedBit ? Aligned : Unaligned > HessianBlockTransposedType;
      |                                                                          ~~~~~~^~~~~~~~~~~~
/nix/store/gbqqdl9r1xvcydlaaybhr4mfk8qkqivn-eigen-3.4.0-unstable-2022-05-19/include/eigen3/Eigen/src/Core/util/Constants.h:167:37: note: declared here
  167 | EIGEN_DEPRECATED const unsigned int AlignedBit = 0x80;
      |                                     ^~~~~~~~~~
[100%] Linking CXX executable rgbd_benchmark
[100%] Built target rgbd_benchmark
Native baseline binary: /home/runner/workspace/weather-adaptive-orbslam/../generated-artifacts/build/baseline/harness/rgbd_benchmark
```

### Untouched SLAM core: direct compiler diagnostic

```text
/home/runner/workspace/weather-adaptive-orbslam/ORB_SLAM2/src/LocalMapping.cc: In member function ‘void ORB_SLAM2::LocalMapping::CreateNewMapPoints()’:
/home/runner/workspace/weather-adaptive-orbslam/ORB_SLAM2/src/LocalMapping.cc:234:9: warning: variable ‘nnew’ set but not used [-Wunused-but-set-variable=]
  234 |     int nnew=0;
      |         ^~~~
/home/runner/workspace/weather-adaptive-orbslam/ORB_SLAM2/src/LoopClosing.cc: In member function ‘void ORB_SLAM2::LoopClosing::CorrectLoop()’:
/home/runner/workspace/weather-adaptive-orbslam/ORB_SLAM2/src/LoopClosing.cc:416:9: warning: use of an operand of type ‘bool’ in ‘operator++’ is deprecated [-Wdeprecated]
  416 |         mnFullBAIdx++;
      |         ^~~~~~~~~~~
In file included from /nix/store/5q6bdxkp7lc70gn9mnf4yiybrx8ry5xq-gcc-16.2.0/include/c++/16.2.0/map:65,
                 from /home/runner/workspace/weather-adaptive-orbslam/ORB_SLAM2/Thirdparty/DBoW2/DBoW2/BowVector.h:14,
                 from /home/runner/workspace/weather-adaptive-orbslam/ORB_SLAM2/include/Frame.h:27:
/nix/store/5q6bdxkp7lc70gn9mnf4yiybrx8ry5xq-gcc-16.2.0/include/c++/16.2.0/bits/stl_map.h: In instantiation of ‘class std::map<ORB_SLAM2::KeyFrame*, g2o::Sim3, std::less<ORB_SLAM2::KeyFrame*>, Eigen::aligned_allocator<std::pair<const ORB_SLAM2::KeyFrame*, g2o::Sim3> > >’:
/home/runner/workspace/weather-adaptive-orbslam/ORB_SLAM2/src/LoopClosing.cc:438:21:   required from here
  438 |     KeyFrameAndPose CorrectedSim3, NonCorrectedSim3;
      |                     ^~~~~~~~~~~~~
/nix/store/5q6bdxkp7lc70gn9mnf4yiybrx8ry5xq-gcc-16.2.0/include/c++/16.2.0/bits/stl_map.h:129:71: error: static assertion failed: std::map must have the same value_type as its allocator
  129 |       static_assert(is_same<typename _Alloc::value_type, value_type>::value,
      |                                                                       ^~~~~
  • ‘std::integral_constant<bool, false>::value’ evaluates to false
make[3]: *** [CMakeFiles/ORB_SLAM2.dir/build.make:121: CMakeFiles/ORB_SLAM2.dir/src/LoopClosing.cc.o] Error 1
make[3]: *** Waiting for unfinished jobs....
make[2]: *** [CMakeFiles/Makefile2:105: CMakeFiles/ORB_SLAM2.dir/all] Error 2
make[1]: *** [CMakeFiles/Makefile2:112: CMakeFiles/ORB_SLAM2.dir/rule] Error 2
make: *** [Makefile:124: ORB_SLAM2] Error 2
```

### Latest MoE native-build diagnostic

```text
   62 |     typedef Eigen::Map<Matrix<double, D, D>, Matrix<double,D,D>::Flags & AlignedBit ? Aligned : Unaligned >  HessianBlockType;
      |                                                                  ~~~~~~^~~~~~~~~~~~
/nix/store/gbqqdl9r1xvcydlaaybhr4mfk8qkqivn-eigen-3.4.0-unstable-2022-05-19/include/eigen3/Eigen/src/Core/util/Constants.h:167:37: note: declared here
  167 | EIGEN_DEPRECATED const unsigned int AlignedBit = 0x80;
      |                                     ^~~~~~~~~~
/home/runner/workspace/weather-adaptive-orbslam/ORB_SLAM2_moe/Thirdparty/g2o/g2o/types/../core/base_binary_edge.h: In instantiation of ‘class g2o::BaseBinaryEdge<2, Eigen::Matrix<double, 2, 1>, g2o::VertexSBAPointXYZ, g2o::VertexSE3Expmap>’:
/home/runner/workspace/weather-adaptive-orbslam/ORB_SLAM2_moe/Thirdparty/g2o/g2o/types/types_six_dof_expmap.h:80:35:   required from here
   80 | class  EdgeSE3ProjectXYZ: public  BaseBinaryEdge<2, Vector2d, VertexSBAPointXYZ, VertexSE3Expmap>{
      |                                   ^~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
/home/runner/workspace/weather-adaptive-orbslam/ORB_SLAM2_moe/Thirdparty/g2o/g2o/types/../core/base_binary_edge.h:59:80: warning: ‘Eigen::AlignedBit’ is deprecated [-Wdeprecated-declarations]
   59 |       typedef Eigen::Map<Matrix<double, Di, Dj>, Matrix<double, Di, Dj>::Flags & AlignedBit ? Aligned : Unaligned > HessianBlockType;
      |                                                                          ~~~~~~^~~~~~~~~~~~
/nix/store/gbqqdl9r1xvcydlaaybhr4mfk8qkqivn-eigen-3.4.0-unstable-2022-05-19/include/eigen3/Eigen/src/Core/util/Constants.h:167:37: note: declared here
  167 | EIGEN_DEPRECATED const unsigned int AlignedBit = 0x80;
      |                                     ^~~~~~~~~~
/home/runner/workspace/weather-adaptive-orbslam/ORB_SLAM2_moe/Thirdparty/g2o/g2o/types/../core/base_binary_edge.h:60:80: warning: ‘Eigen::AlignedBit’ is deprecated [-Wdeprecated-declarations]
   60 |       typedef Eigen::Map<Matrix<double, Dj, Di>, Matrix<double, Dj, Di>::Flags & AlignedBit ? Aligned : Unaligned > HessianBlockTransposedType;
      |                                                                          ~~~~~~^~~~~~~~~~~~
/nix/store/gbqqdl9r1xvcydlaaybhr4mfk8qkqivn-eigen-3.4.0-unstable-2022-05-19/include/eigen3/Eigen/src/Core/util/Constants.h:167:37: note: declared here
  167 | EIGEN_DEPRECATED const unsigned int AlignedBit = 0x80;
      |                                     ^~~~~~~~~~
[100%] Linking CXX executable rgbd_benchmark
[100%] Built target rgbd_benchmark
Native moe binary: /home/runner/workspace/weather-adaptive-orbslam/../generated-artifacts/build/moe/harness/rgbd_benchmark
```

### Research-invariant test evidence

```text

----------------------------------------------------------------------
Ran 12 tests in 1.600s

OK
```

### Repetition and aggregation regression evidence

```text

----------------------------------------------------------------------
Ran 29 tests in 0.152s

OK
```

- `20261107T234035731856Z_baseline_clean_test` (blocked): FileNotFoundError: Actual C++ binary is unavailable: /home/runner/workspace/generated-artifacts/build/baseline/harness/rgbd_benchmark
- `20261107T234035731856Z_baseline_fog_test` (blocked): FileNotFoundError: Actual C++ binary is unavailable: /home/runner/workspace/generated-artifacts/build/baseline/harness/rgbd_benchmark
- `20261107T234035731856Z_baseline_low_light_test` (blocked): FileNotFoundError: Actual C++ binary is unavailable: /home/runner/workspace/generated-artifacts/build/baseline/harness/rgbd_benchmark
- `20261107T234035731856Z_baseline_motion_blur_test` (blocked): FileNotFoundError: Actual C++ binary is unavailable: /home/runner/workspace/generated-artifacts/build/baseline/harness/rgbd_benchmark
- `20261107T234035731856Z_baseline_rain_low_light_test` (blocked): FileNotFoundError: Actual C++ binary is unavailable: /home/runner/workspace/generated-artifacts/build/baseline/harness/rgbd_benchmark
- `20261107T234035731856Z_baseline_rain_test` (blocked): FileNotFoundError: Actual C++ binary is unavailable: /home/runner/workspace/generated-artifacts/build/baseline/harness/rgbd_benchmark
- `20261107T234035731856Z_moe_clean_test` (blocked): FileNotFoundError: Actual C++ binary is unavailable: /home/runner/workspace/generated-artifacts/build/moe/harness/rgbd_benchmark
- `20261107T234035731856Z_moe_fog_test` (blocked): FileNotFoundError: Actual C++ binary is unavailable: /home/runner/workspace/generated-artifacts/build/moe/harness/rgbd_benchmark
- `20261107T234035731856Z_moe_low_light_test` (blocked): FileNotFoundError: Actual C++ binary is unavailable: /home/runner/workspace/generated-artifacts/build/moe/harness/rgbd_benchmark
- `20261107T234035731856Z_moe_motion_blur_test` (blocked): FileNotFoundError: Actual C++ binary is unavailable: /home/runner/workspace/generated-artifacts/build/moe/harness/rgbd_benchmark
- `20261107T234035731856Z_moe_rain_low_light_test` (blocked): FileNotFoundError: Actual C++ binary is unavailable: /home/runner/workspace/generated-artifacts/build/moe/harness/rgbd_benchmark
- `20261107T234035731856Z_moe_rain_test` (blocked): FileNotFoundError: Actual C++ binary is unavailable: /home/runner/workspace/generated-artifacts/build/moe/harness/rgbd_benchmark
- Original upstream CMake requests OpenCV 2/3; the default Replit native package is OpenCV 4. A minimal OpenCV 3.4.20 dependency build succeeded. The expanded legacy-module rebuild was stopped once the direct compiler diagnostic established an unrelated upstream allocator type error.
- GCC 16.2 rejects the pristine loop-closing map allocator: its pair uses `const KeyFrame*` instead of the map's `KeyFrame* const` key type. The user approved identical compile-only corrections in separate baseline/MoE copies. Original source remains intact; whether those copies executed successfully is shown by the actual run statuses above.
- The direct compiler diagnostic supplied matching OpenCV 3.4.20 source headers for unused legacy umbrella declarations, discovered GLEW include paths, and force-included POSIX `unistd.h` through build flags. These do not change original tracking or mapping source.
- The original System API does not expose geometric inlier flags; the frame-log `inliers` field remains empty rather than being fabricated from matched map-point counts.
- The untouched baseline has no internal ORB stage timer. Its overall TrackRGBD latency is measured by the same C++ harness; unmeasured internal-stage fields remain empty.
- Camera hardware is unavailable; no live-camera result is claimed.
- No dense reconstruction, PSNR, SSIM, LPIPS, 3D Gaussian Splatting or Information Bottleneck result is claimed.
- The Docker environment and notebook are executable source deliverables, but they are unverified until their commands actually complete.

## Retained evidence

- `results/summary.csv` and `results/all_runs.json`: every recorded attempt, including original single runs; unavailable metrics stay empty/null.
- `results/repeated_summary.csv`: identity-separated run medians and variation, with availability counts.
- `results/paired_summary.csv` and `results/paired_summary.json`: paired deltas, uncertainty, identities, included run IDs and exclusions.
- `results/single_run_summary.csv` and `results/single_run_report.md`: unchanged pre-repetition measurements and report.
- `results/schedule_*.json`, `results/repetition_hash_lock.json`: complete planned order/seeds and fixed artifact hashes.
- `results/repetition_validation.json`: native seed/order/frame/hash and original-measurement preservation audit.
- `results/run_metadata/`, `results/raw_runs/`: every run attempt and original command/output.
- `results/frame_logs/`, `results/trajectories/`, `results/plots/`: generated only from actual executions.
- `../generated-artifacts/repeated_plots/`: cohort-separated run-median comparisons and optional per-run figures.
- `models/training_history.json`, `models/training_config.yaml`, `models/onnx_manifest.json`: training/export provenance.
- `upstream_manifest.json`, `results/integration.patch`: original-source integrity and explicit integration changes.
- `../generated-artifacts/logs/`: dependency compilation, dataset preparation, training and native inference logs.

Generated datasets, native dependencies and compiled outputs are retained locally but excluded from Git. Small summaries and provenance are retained as project source. Archive or copy the generated evidence before deleting the project.
