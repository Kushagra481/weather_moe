# Weather-adaptive Mixture-of-Experts + original ORB-SLAM2

A native C++/PyTorch RGB-D research benchmark. This is **not a web demo**, a
Python visual-odometry replacement, or a complete 3D Gaussian Splatting SLAM
system. The actual execution record is **[`../test_results.md`](../test_results.md)**.

## Scientific status

The existence of source code, ONNX files, or a notebook does not mean the full
experiment has passed. Consult `test_results.md` for what actually compiled and
ran. Missing trajectories mean unavailable ATE/RPE, not zero error. Short model
training runs validate the pipeline only; they do not establish convergence.

The original upstream source is vendored at commit
`f2e6f51cdc8d067655d90a78c06261378e07e8f3`. `upstream_manifest.json` verifies its
source-file hashes against that upstream archive. Its tracking, local mapping,
loop closing and bundle-adjustment code are not replaced.

## Architecture

```mermaid
flowchart LR
  R[Actual RGB-D frame] --> G[ORB-SLAM2 grayscale frame]
  G --> E[Shared learned CNN encoder]
  E --> Q[Learned router / softmax]
  Q --> K[Top-2 selection]
  E --> K
  K --> A[Selected independent expert]
  K --> B[Second selected independent expert]
  A --> F[Learned-weight confidence fusion]
  B --> F
  F --> O[Confidence-weighted FAST candidates / original ORB descriptors]
  O --> T[Original ORB-SLAM2 tracking and pose]
  R -->|unchanged registered depth| T
  T --> M[Original local mapping / loop closing / bundle adjustment]
```

The router is supervised by known synthetic-degradation labels. Expert heads
learn targets obtained by matching actual clean/degraded ORB detections using
Hamming descriptor consistency and spatial proximity. Training uses individual
expert losses, router loss and a gradient-bearing sparse Top-2 fusion loss.
Training may evaluate every head; **C++ inference invokes only two heads**.
The incoming image itself is not restored or replaced by CNN features.

The deployed encoder and router use persistent separate ONNX sessions so their
wall times can be measured independently. The merged encoder/router graph is
also exported and parity-checked. All graphs contain the same trained weights.

## Commands

Run these from `weather-adaptive-orbslam/` unless otherwise stated.

### 1. Environment

```bash
bash scripts/setup_environment.sh --verify-only
# For a local machine that still needs Python dependencies and the ORT SDK:
bash scripts/setup_environment.sh
```

Requirements: Linux, a C++ compiler, CMake, Eigen, Pangolin, original-compatible
OpenCV 3.x development libraries, Python/PyTorch, and an ONNX Runtime C++ SDK.
Python OpenCV and native C++ OpenCV are separate installations.

Replit's packaged OpenCV 4 does not satisfy the original upstream CMake version
request. To try an unmodified-upstream-compatible dependency without changing
the SLAM algorithm:

```bash
bash scripts/build_opencv3.sh
export OpenCV_DIR="$(pwd)/../generated-artifacts/dependencies/opencv3/share/OpenCV"
```

For nonstandard installations also set `EIGEN3_INCLUDE_DIR`, `Pangolin_DIR`,
`CMAKE_PREFIX_PATH`, and `ONNXRUNTIME_ROOT` as appropriate. Do not describe a
failed native build as an executed SLAM benchmark.

### 2. Dataset and deterministic synthetic weather

```bash
bash scripts/download_dataset.sh
# Or reuse your own downloaded TUM sequence:
python3 -m scripts.prepare_dataset \
  --sequence-root /absolute/path/to/rgbd_dataset_freiburg1_xyz
```

This associates RGB and registered depth timestamps one-to-one within 20 ms,
validates associated files, and generates `data/synthetic/{condition}/`.
Ground truth and depth are unchanged. Images are image-only synthetic
perturbations of real recorded indoor frames, not real weather observations.

`configs/experiment.yaml` is the single experiment configuration. Its dataset
path can be changed to avoid downloading again. Augmentation values control
both training pairs and benchmark images.

### 3. Actual training

```bash
python3 -m scripts.train_moe --config configs/experiment.yaml
# Short pipeline validation only, NOT a converged research result:
OMP_NUM_THREADS=2 python3 -m scripts.train_moe --epochs 2 --max-frames 64
```

Output: `models/weather_moe.pt`, `models/training_history.json`,
`models/training_history.csv`, `models/training_config.yaml`.
The first 70% of associated frames are training, the next 15% validation,
and the last 15% held-out test. A frame limit takes a chronological prefix
within each split; it never randomly mixes adjacent frames between splits.

### 4. Export and sparse-inference parity

```bash
python3 -m scripts.export_onnx --checkpoint models/weather_moe.pt
bash scripts/build_moe_smoke.sh
../generated-artifacts/bin/moe_smoke models \
  data/rgbd_dataset_freiburg1_xyz/rgb/ACTUAL_FRAME.png \
  results/frame_logs/cpp_inference_smoke.csv 100
```

Use an actual PNG filename from the dataset. This native smoke test checks
ONNX deployment only. Repeating one image is not a SLAM/video-sequence benchmark.
Export writes model hashes and its actual numerical parity result to
`models/onnx_manifest.json`. A parity mismatch is an error, not silently ignored.

### 5. Build the actual baseline and integrated version

```bash
bash scripts/build_orbslam2.sh baseline
bash scripts/build_orbslam2.sh moe
```

By default, the build applies the user-approved compiler-only allocator correction
identically in `ORB_SLAM2_baseline_compat/` and `ORB_SLAM2_moe/`. The pristine
`ORB_SLAM2/` source remains byte-unchanged. Review
`results/compiler_compatibility_{baseline,moe}.patch`; run metadata labels these
as compiler-compatible ports, not byte-unmodified upstream executables.
Set `COMPILER_COMPATIBILITY=0` to attempt a pristine build on an older toolchain.

The baseline uses the original tracking, mapping and loop-closing algorithms with an external headless
RGB-D benchmark driver. The modified source is copied to `ORB_SLAM2_moe/`;
`results/integration.patch` is the reviewable diff. The patcher never overwrites
an existing modified source tree. To intentionally regenerate, choose a fresh
destination with its CLI; do not delete another research run without archiving it.

Native binaries:

```text
../generated-artifacts/build/baseline/harness/rgbd_benchmark
../generated-artifacts/build/moe/harness/rgbd_benchmark
```

Both use the real `System::TrackRGBD` interface. Visualization is disabled,
but mapping, loop closing and BA remain enabled. The baseline does not link
the MoE module or make neural inference calls.
Both runners use `Camera.RGB: 0` for OpenCV's BGR decoding; camera calibration,
depth scaling and ORB parameters are otherwise identical. Training and weather
preparation use the same BGR-to-grayscale conversion.

### 6. Execute baseline and MoE experiments

```bash
# Paired experiments should be launched together, not in separate mode invocations:
python3 -m scripts.run_benchmark --mode both --split test --repetitions 6 --seed 2026
```

The default matrix covers clean, rain, fog, low-light, blur and compound
rain+low-light. A compound baseline is included for a fair comparator.
Snow is prepared and can be run with `--conditions snow`.

For a full-sequence baseline sanity check:

```bash
python3 -m scripts.run_benchmark --mode both --split full --conditions clean --repetitions 6 --seed 2026
```

Full-sequence MoE runs include training frames: label these **in-sample
diagnostics**, not held-out results. Published full-sequence results and a
held-out subsequence are not directly comparable.

Every invocation retains its command, binary/model hashes, configuration,
environment, stdout/stderr, actual per-frame CSV and any genuine exported
trajectory. A missing executable or tracking failure produces a failure record,
not substitute output.

The default is **six** repetitions (minimum five). Each condition gets three
baseline-first and three MoE-first adjacent pairs, shuffled with a recorded
schedule seed; odd repetition counts differ by at most one. Conditions are
reshuffled per repetition. The paired native seed is `seed + repetition - 1`.
Only execution order is randomized: frames remain strictly chronological and
identical within each pair. Six repeats measure native scheduling/seed
variation, not six independent datasets or independently trained models.

`results/repetition_hash_lock.json` pins the current checkpoint, ONNX files and
both native executable hashes. The initial lock is checked against retained
successful measurements; subsequent runs verify it before and after each
process. Do not delete/replace this lock to mix a new checkpoint into this
experiment. A new model/build is a separate experiment with a separate output
root and lock (`--config`, `--hash-lock`). No native sources are rebuilt by this
runner. It saves every planned attempt before execution, so interruptions are
visible as `not_started`/`running` rather than quietly disappearing.

Single-mode invocations are supported for diagnostics but do **not** form paired
comparisons with a separately launched experiment. Preserve the complete
`results/` directory, including raw logs and trajectories, not just the best run.

MoE runtime camera settings:

```yaml
WeatherMoE.Enable: 1
WeatherMoE.ModelDirectory: "/absolute/path/to/models"
WeatherMoE.InputWidth: 320
WeatherMoE.InputHeight: 240
WeatherMoE.ConfidenceThreshold: 0.05
WeatherMoE.ExecutionProvider: "CPUExecutionProvider"
```

Request `CUDAExecutionProvider` only with a CUDA-enabled native ORT SDK and
working CUDA libraries. A missing provider/model or inference failure is
reported explicitly; there is no silent switch to fake or rule-based output.

### 7. Evaluate and retain results

```bash
python3 -m scripts.evaluate --test-results ../test_results.md
python3 -m unittest discover -s tests -v
```

Outputs:

- `../test_results.md` and `results/report.md`.
- `results/summary.csv`, `results/frame_logs/`, `results/trajectories/`.
- `results/run_metadata/`, `results/raw_runs/`.
- `results/all_runs.json`: all attempts, including failed/blocked/incomplete ones.
- `results/repeated_summary.csv`: run medians, sample std, IQR, MAD and range,
  separated by experiment, condition, split, mode, source variant, checkpoint,
  executable and shared protocol identity.
- `results/paired_summary.csv` / `.json`: run-paired MoE-minus-baseline
  differences, availability/exclusion counts, member run IDs and 95% percentile
  bootstrap intervals for median differences (20,000 pair resamples, seed 2026).
- `results/single_run_summary.csv` / `single_run_report.md`: unchanged original
  measurements and report; these are not extra paired repeats.
- `results/schedule_*.json`, `results/repetition_hash_lock.json`: planned seeds,
  execution order and pinned artifact identities.
- `../generated-artifacts/repeated_plots/`: median comparison plots. Pass
  `--all-plots` to also draw each repetition's trajectory/frame series.
  Existing single-run plots remain in `results/plots/`.
- `notebooks/weather_moe_orbslam2.ipynb` calls these exact project commands.

Failed runs are retained but are not valid metric observations. A valid ATE
does not imply valid one-second RPE or latency. Unavailable values remain empty
in CSV and null/absent in JSON, never zero. Pairing requires the same experiment,
condition, split, checkpoint, protocol, frozen artifacts, pair ID, repetition
and native seed; source/binary variants are reported separately. Legacy
single-run evidence is separate from paired repetition cohorts. Fewer than two
available pairs yield no uncertainty interval. Bootstrap intervals with six
pairs are descriptive and unadjusted for multiple metrics/conditions; they are
not a significance test or evidence of real-weather robustness. Container
latencies remain shared-machine measurements, not isolated-hardware claims.

ATE is evaluated with evo after timestamp association and SE(3) alignment
without scale correction. RPE uses a stated fixed 1-second delta. Absent or
insufficient trajectories stay unavailable. No dense-reconstruction metrics
are reported. The unchanged baseline API does not expose geometric inlier
flags, so that column remains empty; tracked map-point matches are not falsely
labelled inliers.

### Local Docker compatibility fallback

Docker is **not run inside Replit**. From a local machine with Docker:

```bash
cd weather-adaptive-orbslam
docker build -t weather-adaptive-orbslam .
docker run --rm -it \
  -v "$PWD/data:/work/weather-adaptive-orbslam/data" \
  -v "$PWD/models:/work/weather-adaptive-orbslam/models" \
  -v "$PWD/results:/work/weather-adaptive-orbslam/results" \
  weather-adaptive-orbslam
```

The Dockerfile provides GCC 7/Eigen 3.3/Pangolin 0.6 and built OpenCV 3.4 for
the original source, plus Python 3.10 and a CPU ONNX Runtime SDK. Its existence
is not a claim that the image or native benchmark has been verified. Save
`/work/test_results.md` back to your host after evaluation, or pass a report
path within the mounted `results` directory.

## Retention and limitations

Large datasets, source dependency builds, binaries and generated figures are
excluded from Git but retained on disk. `test_results.md`, source manifests,
small numerical frame/trajectory logs, native stdout/stderr and per-run
provenance are retained, including every repeat rather than only a winning run.
Copy/archive the results
before deleting the project. A short single-sequence experiment cannot
establish broad real-weather generalization or an industry-wide performance
claim. Repetitions assess repeatability on this sequence; multiple sequences,
independent training sequences and isolated-hardware timing remain later
research steps.
