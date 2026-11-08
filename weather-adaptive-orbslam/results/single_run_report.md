# Test results — weather-adaptive ORB-SLAM2

This file contains only observed execution results. Missing SLAM trajectories are not replaced with inferred or simulated results.
Unless otherwise stated, retained-evidence paths are relative to `weather-adaptive-orbslam/`.

## Key findings from actual runs

- Held-out ATE improved in 3/6 paired conditions and worsened in 3/6. These are single-run observations, not a consistent weather-robustness improvement.
- Paired mean TrackRGBD latency differences (MoE minus baseline): 1.799 to 2.963 ms.
- 14 actual native runs; 3012 RGB-D frame processings across repeated conditions/modes, not that many unique source frames.
- Both versions tracked every frame in these runs. No tracking-coverage improvement is demonstrated by this test.
- Full-sequence clean MoE results are **in-sample diagnostics**, because part of that sequence was used in training. Only the contiguous held-out rows are generalization tests.
- The retained checkpoint is a short smoke-validation training run, not a converged production model. No industry-leading or statistically significant result is claimed.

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

| mode | condition | split | status | ate_rmse_m | rpe_translation_rmse_m_1s | rpe_rotation_rmse_deg_1s | tracked_frames_percent | trajectory_coverage_percent |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| baseline | clean | test | completed | 0.00618144 | 0.0107534 | 0.568799 | 100 | 100 |
| baseline | fog | test | completed | 0.00589117 | 0.0098955 | 0.543755 | 100 | 100 |
| baseline | low_light | test | completed | 0.00610221 | 0.0108255 | 0.579394 | 100 | 100 |
| baseline | motion_blur | test | completed | 0.00651158 | 0.0112517 | 0.602137 | 100 | 100 |
| baseline | rain_low_light | test | completed | 0.00615785 | 0.0104897 | 0.574248 | 100 | 100 |
| baseline | rain | test | completed | 0.00594671 | 0.0101316 | 0.565324 | 100 | 100 |
| moe | clean | test | completed | 0.00590921 | 0.0105645 | 0.559283 | 100 | 100 |
| moe | fog | test | completed | 0.00614898 | 0.0109732 | 0.600165 | 100 | 100 |
| moe | low_light | test | completed | 0.00685794 | 0.0118556 | 0.65008 | 100 | 100 |
| moe | motion_blur | test | completed | 0.00595299 | 0.00989759 | 0.56161 | 100 | 100 |
| moe | rain_low_light | test | completed | 0.00636948 | 0.0112449 | 0.595477 | 100 | 100 |
| moe | rain | test | completed | 0.00580338 | 0.0103144 | 0.590582 | 100 | 100 |
| baseline | clean | full | completed | 0.0102457 | 0.0164338 | 1.0263 | 100 | 99.7475 |
| moe | clean | full | completed | 0.0097333 | 0.0155585 | 1.01622 | 100 | 99.7475 |

### Tracking, recovery and feature counts

Map-point match counts are not geometric inlier counts; unavailable inlier flags are not invented.

| mode | condition | split | tracking_loss_events | successful_relocalizations | keypoints_mean | tracked_map_points_mean |
| --- | --- | --- | --- | --- | --- | --- |
| baseline | clean | test | 0 | 0 | 1006.24 | 439.916 |
| baseline | fog | test | 0 | 0 | 1005.24 | 416.378 |
| baseline | low_light | test | 0 | 0 | 1006.34 | 368.378 |
| baseline | motion_blur | test | 0 | 0 | 1004.84 | 430.445 |
| baseline | rain_low_light | test | 0 | 0 | 1006.12 | 319.277 |
| baseline | rain | test | 0 | 0 | 1007.01 | 354.782 |
| moe | clean | test | 0 | 0 | 1006.73 | 451.622 |
| moe | fog | test | 0 | 0 | 1004.71 | 445.437 |
| moe | low_light | test | 0 | 0 | 1006.39 | 396.345 |
| moe | motion_blur | test | 0 | 0 | 1003.82 | 464.924 |
| moe | rain_low_light | test | 0 | 0 | 1006.97 | 346.16 |
| moe | rain | test | 0 | 0 | 1006.33 | 399.798 |
| baseline | clean | full | 0 | 0 | 1005.96 | 380.362 |
| moe | clean | full | 0 | 0 | 1005.79 | 392.167 |

### End-to-end tracking latency and memory

Times are milliseconds; peak RAM is MiB. These are TrackRGBD measurements, not standalone neural timings. Wall FPS includes pacing, I/O and shutdown.

| mode | condition | split | tracking_mean_ms | tracking_median_ms | tracking_p90_ms | tracking_p95_ms | tracking_p99_ms | tracking_max_ms | tracking_fps | wall_fps | peak_rss_mib |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| baseline | clean | test | 14.5441 | 14.0288 | 15.5631 | 16.6302 | 25.4303 | 31.8999 | 68.7562 | 12.9691 | 466.84 |
| baseline | fog | test | 13.4428 | 12.6357 | 15.7301 | 18.6297 | 25.9723 | 30.9441 | 74.3891 | 28.4782 | 465.992 |
| baseline | low_light | test | 16.8069 | 16.324 | 19.7561 | 23.3222 | 27.515 | 37.893 | 59.4992 | 24.526 | 467.621 |
| baseline | motion_blur | test | 13.541 | 13.1794 | 15.7632 | 17.6113 | 19.3274 | 21.6803 | 73.8499 | 27.44 | 465.57 |
| baseline | rain_low_light | test | 15.4217 | 15.0585 | 16.8508 | 19.2793 | 20.8506 | 25.6321 | 64.8436 | 26.137 | 466.477 |
| baseline | rain | test | 14.3244 | 13.552 | 16.5972 | 19.4989 | 24.0914 | 39.5207 | 69.8111 | 25.6723 | 466 |
| moe | clean | test | 17.1549 | 16.329 | 18.8796 | 20.559 | 34.489 | 54.7062 | 58.2925 | 29.2505 | 496.922 |
| moe | fog | test | 15.7605 | 14.5614 | 18.6509 | 23.1173 | 30.2022 | 48.8006 | 63.4496 | 29.6158 | 492.188 |
| moe | low_light | test | 18.6056 | 18.1197 | 20.3099 | 22.042 | 26.5645 | 36.4552 | 53.7471 | 29.4856 | 495.328 |
| moe | motion_blur | test | 15.8646 | 15.0512 | 16.9929 | 18.7895 | 27.5905 | 64.3522 | 63.0333 | 29.636 | 497 |
| moe | rain_low_light | test | 18.3851 | 17.9322 | 19.5547 | 21.9368 | 27.4979 | 43.4961 | 54.3919 | 29.7211 | 493.777 |
| moe | rain | test | 16.5854 | 16.3856 | 17.4738 | 18.3191 | 27.8033 | 40.0558 | 60.2939 | 29.8114 | 498.199 |
| baseline | clean | full | 15.423 | 15.1366 | 17.5137 | 19.3959 | 22.9395 | 31.1991 | 64.8382 | 25.895 | 529.703 |
| moe | clean | full | 17.8856 | 17.4435 | 19.8062 | 22.8389 | 28.7657 | 39.9551 | 55.911 | 29.4516 | 564.691 |

### Measured MoE stages and paired baseline differences

The tracking-time difference includes changes in downstream work and asynchronous scheduling; it is not identical to pure neural inference cost. Positive ATE reduction means lower error than the matching baseline; negative values mean worse error. Single-run differences are not statistical significance.

| condition | split | encoder_mean_ms | router_mean_ms | expert_0_mean_ms | expert_1_mean_ms | total_moe_mean_ms | orb_extraction_mean_ms | moe_overhead_mean_tracking_ms | ate_reduction_vs_baseline_percent |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| clean | test | 1.1954 | 0.0409579 | 0.2354 | 0.227762 | 2.19229 | 7.88595 | 2.61074 | 4.404 |
| fog | test | 1.25178 | 0.0404524 | 0.239491 | 0.23491 | 1.98555 | 6.7495 | 2.31771 | -4.37617 |
| low_light | test | 1.13045 | 0.0456624 | 0.241757 | 0.235036 | 1.87246 | 10.1629 | 1.79869 | -12.3846 |
| motion_blur | test | 1.18572 | 0.0449757 | 0.233668 | 0.225547 | 1.94704 | 6.79287 | 2.32363 | 8.57847 |
| rain_low_light | test | 1.12008 | 0.0415268 | 0.23807 | 0.226084 | 1.82879 | 10.5799 | 2.96337 | -3.43681 |
| rain | test | 1.23803 | 0.0435661 | 0.24586 | 0.224728 | 1.94724 | 8.26315 | 2.26106 | 2.41022 |
| clean | full | 1.07296 | 0.0348328 | 0.236062 | 0.224743 | 1.86652 | 7.61472 | 2.46258 | 5.0014 |

### Actual expert selection

Expert-time columns above refer to selected rank 0/1, not fixed expert IDs. This table counts unordered selected pairs; mean sparse fusion weights are zero for experts not selected on a frame. Selection diversity alone does not establish expert specialization.

| condition | split | routing_unique_pairs | routing_dominant_pair | routing_dominant_pair_percent | expert_0_mean_weight | expert_1_mean_weight | expert_2_mean_weight | expert_3_mean_weight | expert_4_mean_weight |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| clean | test | 1 | 1+3 | 100 | 0 | 0.552525 | 0 | 0.447475 | 0 |
| fog | test | 2 | 1+2 | 68.0672 | 0 | 0.586147 | 0.285988 | 0.127865 | 0 |
| low_light | test | 1 | 1+3 | 100 | 0 | 0.547035 | 0 | 0.452965 | 0 |
| motion_blur | test | 1 | 1+3 | 100 | 0 | 0.554998 | 0 | 0.445002 | 0 |
| rain_low_light | test | 1 | 1+3 | 100 | 0 | 0.545587 | 0 | 0.454413 | 0 |
| rain | test | 1 | 1+3 | 100 | 0 | 0.552265 | 0 | 0.447735 | 0 |
| clean | full | 1 | 1+3 | 100 | 0 | 0.5467 | 0 | 0.4533 | 0 |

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

- See native build and experiment metadata for current verification status.
- Original upstream CMake requests OpenCV 2/3; the default Replit native package is OpenCV 4. A minimal OpenCV 3.4.20 dependency build succeeded. The expanded legacy-module rebuild was stopped once the direct compiler diagnostic established an unrelated upstream allocator type error.
- GCC 16.2 rejects the pristine loop-closing map allocator: its pair uses `const KeyFrame*` instead of the map's `KeyFrame* const` key type. The user approved identical compile-only corrections in separate baseline/MoE copies. Original source remains intact; whether those copies executed successfully is shown by the actual run statuses above.
- The direct compiler diagnostic supplied matching OpenCV 3.4.20 source headers for unused legacy umbrella declarations, discovered GLEW include paths, and force-included POSIX `unistd.h` through build flags. These do not change original tracking or mapping source.
- The original System API does not expose geometric inlier flags; the frame-log `inliers` field remains empty rather than being fabricated from matched map-point counts.
- The untouched baseline has no internal ORB stage timer. Its overall TrackRGBD latency is measured by the same C++ harness; unmeasured internal-stage fields remain empty.
- Camera hardware is unavailable; no live-camera result is claimed.
- No dense reconstruction, PSNR, SSIM, LPIPS, 3D Gaussian Splatting or Information Bottleneck result is claimed.
- The Docker environment and notebook are executable source deliverables, but they are unverified until their commands actually complete.

## Retained evidence

- `results/summary.csv`: latest recorded run per mode, condition and split; unavailable metrics stay empty.
- `results/run_metadata/`, `results/raw_runs/`: every run attempt and original command/output.
- `results/frame_logs/`, `results/trajectories/`, `results/plots/`: generated only from actual executions.
- `models/training_history.json`, `models/training_config.yaml`, `models/onnx_manifest.json`: training/export provenance.
- `upstream_manifest.json`, `results/integration.patch`: original-source integrity and explicit integration changes.
- `../generated-artifacts/logs/`: dependency compilation, dataset preparation, training and native inference logs.

Generated datasets, native dependencies and compiled outputs are retained locally but excluded from Git. Small summaries and provenance are retained as project source. Archive or copy the generated evidence before deleting the project.
