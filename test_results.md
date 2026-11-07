# Test results — weather-adaptive ORB-SLAM2

This file contains only observed execution results. Missing SLAM trajectories are not replaced with inferred or simulated results.

## Research benchmark standards

There is no universal industry-wide SLAM pass/fail accuracy or FPS threshold. This project specifies the established TUM RGB-D ATE/RPE protocol and the unchanged ORB-SLAM2 core as its intended primary comparator. A comparator that did not compile has no measured accuracy or throughput.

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
- The benchmark explicitly uses BGR decoding (`Camera.RGB: 0`) in both modes, matching training and image preparation; intrinsics, distortion, depth scaling and ORB settings are otherwise identical.
- Shared CPU/container timings are not isolated hardware measurements and must not be compared directly with other machines' latency.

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

Native smoke test: 100 real C++ ONNX inferences on one actual TUM frame, repeated. This is **not a video-sequence or SLAM benchmark**. Cold start is included in the 'all iterations' row.

| sample | moe_mean_ms | moe_median_ms | moe_p90_ms | moe_p95_ms | moe_p99_ms | moe_max_ms |
| --- | --- | --- | --- | --- | --- | --- |
| all iterations | 6.55287 | 6.96527 | 9.96004 | 11.4718 | 12.6961 | 13.2303 |
| after first iteration | 6.48543 | 6.93929 | 9.81242 | 11.0881 | 12.5634 | 12.6907 |

Raw per-stage measurements and learned selected IDs/weights: `results/frame_logs/cpp_inference_smoke.csv`.

## Actual SLAM benchmark results

`blocked` means the required native executable could not be launched; it is not an observed tracking failure. Such rows have no ATE, RPE, SLAM FPS, or tracking-robustness measurement.

| mode | condition | split | status | ate_rmse_m | rpe_translation_rmse_m_1s | tracking_mean_ms | tracking_fps | tracked_frames_percent |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| baseline | clean | test | blocked | unavailable | unavailable | unavailable | unavailable | unavailable |
| baseline | fog | test | blocked | unavailable | unavailable | unavailable | unavailable | unavailable |
| baseline | low_light | test | blocked | unavailable | unavailable | unavailable | unavailable | unavailable |
| baseline | motion_blur | test | blocked | unavailable | unavailable | unavailable | unavailable | unavailable |
| baseline | rain_low_light | test | blocked | unavailable | unavailable | unavailable | unavailable | unavailable |
| baseline | rain | test | blocked | unavailable | unavailable | unavailable | unavailable | unavailable |
| moe | clean | test | blocked | unavailable | unavailable | unavailable | unavailable | unavailable |
| moe | fog | test | blocked | unavailable | unavailable | unavailable | unavailable | unavailable |
| moe | low_light | test | blocked | unavailable | unavailable | unavailable | unavailable | unavailable |
| moe | motion_blur | test | blocked | unavailable | unavailable | unavailable | unavailable | unavailable |
| moe | rain_low_light | test | blocked | unavailable | unavailable | unavailable | unavailable | unavailable |
| moe | rain | test | blocked | unavailable | unavailable | unavailable | unavailable | unavailable |

**No successfully evaluated ORB-SLAM2 trajectory is available. There is no measured evidence yet that the MoE improves tracking accuracy, robustness or end-to-end SLAM latency.**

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

### Research-invariant test evidence

```text

----------------------------------------------------------------------
Ran 11 tests in 0.240s

OK
```

- `baseline / clean`: FileNotFoundError: Actual C++ binary is unavailable: /home/runner/workspace/generated-artifacts/build/baseline/harness/rgbd_benchmark
- `baseline / fog`: FileNotFoundError: Actual C++ binary is unavailable: /home/runner/workspace/generated-artifacts/build/baseline/harness/rgbd_benchmark
- `baseline / low_light`: FileNotFoundError: Actual C++ binary is unavailable: /home/runner/workspace/generated-artifacts/build/baseline/harness/rgbd_benchmark
- `baseline / motion_blur`: FileNotFoundError: Actual C++ binary is unavailable: /home/runner/workspace/generated-artifacts/build/baseline/harness/rgbd_benchmark
- `baseline / rain_low_light`: FileNotFoundError: Actual C++ binary is unavailable: /home/runner/workspace/generated-artifacts/build/baseline/harness/rgbd_benchmark
- `baseline / rain`: FileNotFoundError: Actual C++ binary is unavailable: /home/runner/workspace/generated-artifacts/build/baseline/harness/rgbd_benchmark
- `moe / clean`: FileNotFoundError: Actual C++ binary is unavailable: /home/runner/workspace/generated-artifacts/build/moe/harness/rgbd_benchmark
- `moe / fog`: FileNotFoundError: Actual C++ binary is unavailable: /home/runner/workspace/generated-artifacts/build/moe/harness/rgbd_benchmark
- `moe / low_light`: FileNotFoundError: Actual C++ binary is unavailable: /home/runner/workspace/generated-artifacts/build/moe/harness/rgbd_benchmark
- `moe / motion_blur`: FileNotFoundError: Actual C++ binary is unavailable: /home/runner/workspace/generated-artifacts/build/moe/harness/rgbd_benchmark
- `moe / rain_low_light`: FileNotFoundError: Actual C++ binary is unavailable: /home/runner/workspace/generated-artifacts/build/moe/harness/rgbd_benchmark
- `moe / rain`: FileNotFoundError: Actual C++ binary is unavailable: /home/runner/workspace/generated-artifacts/build/moe/harness/rgbd_benchmark
- Original upstream CMake requests OpenCV 2/3; the default Replit native package is OpenCV 4. A minimal OpenCV 3.4.20 dependency build succeeded. The expanded legacy-module rebuild was stopped once the direct compiler diagnostic established an unrelated upstream allocator type error.
- GCC 16.2 rejects the original loop-closing map allocator: its pair uses `const KeyFrame*` instead of the map's `KeyFrame* const` key type. This report does not silently patch the supposedly unchanged baseline. The original source remains intact; no complete native SLAM executable or trajectory has been produced.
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
