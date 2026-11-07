# Weather-Adaptive ORB-SLAM2 Research Benchmark

A native C++/PyTorch experiment integrating trained sparse neural feature reliability into the original ORB-SLAM2 RGB-D pipeline.

## Run & Operate

- Run research commands from `weather-adaptive-orbslam/`.
- `python3 -m scripts.prepare_dataset --download`
- `python3 -m scripts.train_moe` and `python3 -m scripts.export_onnx`
- `bash scripts/build_orbslam2.sh baseline` and `bash scripts/build_orbslam2.sh moe`
- `python3 -m scripts.run_benchmark --mode both --split test`
- `python3 -m scripts.evaluate --test-results ../test_results.md`
- `python3 -m unittest discover -s tests -v`
- Full details and native dependency setup: `weather-adaptive-orbslam/README.md`.

## Stack

- Original upstream ORB-SLAM2, C++ and actual TUM RGB-D frames.
- PyTorch training, actual ORB feature-repeatability targets, learned Top-2 routing.
- ONNX Runtime C++ inference, no inference server or Python deployment process.
- Existing pnpm/API/canvas scaffolds are not the research product; do not build an unrelated frontend.

## Where things live

- Native/Python source, notebook and configuration: `weather-adaptive-orbslam/`.
- User-requested current results record: root `test_results.md`.
- Per-run provenance and reports: `weather-adaptive-orbslam/results/`.
- Generated dependency builds, binaries and logs: `generated-artifacts/` (not Git).

## Architecture decisions

- Keep the baseline core unchanged; apply the MoE patch only to a separate source copy.
- Export both merged encoder/router and split graphs. Deployment uses split graphs for honest independent stage timings.
- Keep train/validation/test frames chronologically disjoint. Full-sequence MoE results include training frames and must be marked in-sample.
- Fail explicitly on missing models/providers/trajectories; never fabricate successful results or silently substitute VO.

## Product

- Compare baseline and integrated SLAM on the same actual RGB-D frames.
- Report TUM-style ATE/RPE with metric SE(3) alignment and no RGB-D scale correction.
- Preserve real logs, failed attempts, latency distributions and model/environment provenance.

## User preferences

- The user requires an actual research implementation, not a frontend demo.
- Keep measured results and comparisons with established SLAM benchmark practice in `test_results.md`.
- Never claim real-weather validation, dense reconstruction, Gaussian Splatting, or fabricated improvements.

## Gotchas

- Python OpenCV wheels and native C++ OpenCV are separate dependencies.
- Original upstream CMake requests OpenCV 2/3, not the default native OpenCV 4 package.
- Nested Git metadata may disappear in project snapshots; use the pinned source manifest, not a parent repository's HEAD, for upstream provenance.
- Report actual verification status. A source file or Dockerfile existing does not imply its experiment executed.

## Pointers

- `weather-adaptive-orbslam/upstream_manifest.json` verifies the untouched source.
- `weather-adaptive-orbslam/results/integration.patch` records the explicit integration changes.
