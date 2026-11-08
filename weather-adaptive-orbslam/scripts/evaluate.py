#!/usr/bin/env python3
"""Evaluate recorded executions with evo and produce evidence-only reports."""
import argparse
import copy
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import torch
import yaml
from evo.core import metrics, sync
from evo.tools import file_interface

from scripts.run_benchmark import environment
from scripts.verify_upstream import verify

COLORS = ("#61A9BD", "#CED14E", "#44986D", "#DD83C9", "#1F74AD")


def fixed_time_rpe(reference, estimated, delta_seconds=1.0, relative_tolerance=0.1):
    """TUM fixed-delta SE(3) RPE, pairing nearest estimated times at a stated lag.

    evo exposes Unit.seconds but its RPE implementation does not accept it.
    Do not silently change a one-second protocol into a one-frame protocol.
    """
    times = estimated.timestamps
    translations, rotations = [], []
    for index, timestamp in enumerate(times):
        desired = timestamp + delta_seconds
        right = int(np.searchsorted(times, desired))
        candidates = [j for j in (right - 1, right) if index < j < len(times)]
        if not candidates:
            continue
        later = min(candidates, key=lambda j: abs(times[j] - desired))
        if abs((times[later] - timestamp) - delta_seconds) > delta_seconds * relative_tolerance:
            continue
        reference_delta = np.linalg.inv(reference.poses_se3[index]) @ reference.poses_se3[later]
        estimate_delta = np.linalg.inv(estimated.poses_se3[index]) @ estimated.poses_se3[later]
        error = np.linalg.inv(reference_delta) @ estimate_delta
        translations.append(float(np.linalg.norm(error[:3, 3])))
        cosine = np.clip((np.trace(error[:3, :3]) - 1) / 2, -1, 1)
        rotations.append(float(np.degrees(np.arccos(cosine))))
    if not translations:
        raise ValueError("No trajectory pose pairs satisfy the one-second RPE interval")
    return {
        "rpe_translation_rmse_m_1s": float(np.sqrt(np.mean(np.square(translations)))),
        "rpe_rotation_rmse_deg_1s": float(np.sqrt(np.mean(np.square(rotations)))),
        "rpe_1s_pairs": len(translations),
    }


def latency_statistics(values, prefix="tracking"):
    values = np.asarray(values, dtype=np.float64)
    values = values[np.isfinite(values)]
    if not len(values):
        return {}
    return {
        f"{prefix}_mean_ms": float(values.mean()),
        f"{prefix}_median_ms": float(np.median(values)),
        f"{prefix}_p90_ms": float(np.percentile(values, 90)),
        f"{prefix}_p95_ms": float(np.percentile(values, 95)),
        f"{prefix}_p99_ms": float(np.percentile(values, 99)),
        f"{prefix}_max_ms": float(values.max()),
    }


def evaluate_trajectory(groundtruth, estimate, expected_frames, max_delta=0.02):
    if not Path(estimate).is_file():
        return {"trajectory_status": "unavailable", "trajectory_error": "No trajectory produced"}, None
    try:
        reference = file_interface.read_tum_trajectory_file(groundtruth)
        estimated = file_interface.read_tum_trajectory_file(estimate)
        reference, estimated = sync.associate_trajectories(reference, estimated, max_diff=max_delta)
        if reference.num_poses < 3:
            raise ValueError("Fewer than three timestamp-associated poses")
        # RGB-D has metric depth: rigid alignment, never automatic scale correction.
        aligned = copy.deepcopy(estimated)
        aligned.align(reference, correct_scale=False, correct_only_scale=False)
        ate = metrics.APE(metrics.PoseRelation.translation_part)
        ate.process_data((reference, aligned))
        stats = ate.get_all_statistics()
        output = {
            "trajectory_status": "evaluated",
            "associated_poses": reference.num_poses,
            "trajectory_coverage_percent": 100 * reference.num_poses / expected_frames,
            "ate_rmse_m": float(stats["rmse"]),
            "ate_mean_m": float(stats["mean"]),
            "ate_median_m": float(stats["median"]),
            "ate_max_m": float(stats["max"]),
        }
        try:
            output.update(fixed_time_rpe(reference, aligned))
        except Exception as error:
            output["rpe_unavailable_reason"] = str(error)
        return output, (reference, aligned)
    except Exception as error:
        return {"trajectory_status": "unavailable", "trajectory_error": str(error)}, None


def plot_training(history_path, plots):
    if not history_path.is_file():
        return
    history = json.loads(history_path.read_text())
    if not history:
        return
    figure, axis = plt.subplots(figsize=(7, 4))
    epochs = [row["epoch"] for row in history]
    for color, phase in zip(COLORS, ("train", "validation")):
        axis.plot(epochs, [row[f"{phase}_loss"] for row in history], marker="o",
                  color=color, label=phase)
    axis.set(xlabel="Epoch", ylabel="Actual training objective", title="Training and held-out validation loss")
    axis.legend()
    figure.tight_layout()
    figure.savefig(plots / "training_loss.png", dpi=160)
    plt.close(figure)


def plot_frame_series(log, run_id, plots):
    for columns, name, ylabel in (
        (["keypoints", "tracked_map_points"], "features", "Count"),
        (["weight_0", "weight_1"], "expert_weights", "Normalized selected-expert weight"),
        (["tracking_ms", "total_moe_ms"], "latency", "Milliseconds"),
    ):
        figure, axis = plt.subplots(figsize=(9, 4))
        plotted = False
        for color, column in zip(COLORS, columns):
            if column in log and log[column].notna().any():
                axis.plot(log["frame"], log[column], color=color, label=column, linewidth=1)
                plotted = True
        if plotted:
            axis.set(xlabel="Processed frame", ylabel=ylabel, title=run_id)
            axis.legend()
            figure.tight_layout()
            figure.savefig(plots / f"{run_id}_{name}.png", dpi=140)
        plt.close(figure)
    if "expert_0" in log and log["expert_0"].notna().any():
        routed = pd.concat([log["expert_0"], log["expert_1"]]).dropna().astype(int)
        counts = routed.value_counts().reindex(range(5), fill_value=0)
        figure, axis = plt.subplots(figsize=(6, 4))
        axis.bar(counts.index, counts.values, color=COLORS[0])
        axis.set(xlabel="Learned expert ID", ylabel="Actual session invocations", title="Top-2 routing distribution")
        figure.tight_layout()
        figure.savefig(plots / f"{run_id}_routing.png", dpi=140)
        plt.close(figure)
        weights = np.zeros((len(log), 5), dtype=float)
        for rank in (0, 1):
            for row, (expert_id, weight) in enumerate(zip(log[f"expert_{rank}"], log[f"weight_{rank}"])):
                if pd.notna(expert_id) and 0 <= int(expert_id) < 5 and pd.notna(weight):
                    weights[row, int(expert_id)] = float(weight)
        figure, axis = plt.subplots(figsize=(9, 4))
        axis.stackplot(log["frame"], weights.T, labels=[f"Expert {idx}" for idx in range(5)], colors=COLORS)
        axis.set(xlabel="Processed frame", ylabel="Actual sparse fusion weight",
                 ylim=(0, 1), title="Per-expert routing weights")
        axis.legend(loc="upper right")
        figure.tight_layout()
        figure.savefig(plots / f"{run_id}_per_expert_weights.png", dpi=140)
        plt.close(figure)


def comparison_plots(summary, plots):
    if summary.empty:
        return
    for metric, name, ylabel in (
        ("ate_rmse_m", "ate_comparison", "ATE RMSE (m; SE(3), no scale correction)"),
        ("tracking_mean_ms", "latency_comparison", "Mean TrackRGBD latency (ms)"),
        ("tracking_fps", "fps_comparison", "Throughput from mean tracking time (frames/s)"),
        ("tracking_p95_ms", "p95_comparison", "P95 TrackRGBD latency (ms)"),
        ("tracking_p99_ms", "p99_comparison", "P99 TrackRGBD latency (ms)"),
    ):
        if metric not in summary or summary[metric].notna().sum() == 0:
            continue
        # Do not mix full-sequence diagnostic runs with held-out test runs.
        for split in summary["split"].unique():
            subset = summary[summary["split"] == split]
            pivot = subset.pivot_table(index="condition", columns="mode", values=metric, aggfunc="last")
            if pivot.empty:
                continue
            axis = pivot.plot(kind="bar", color=COLORS[:2], figsize=(9, 4), rot=25)
            axis.set(ylabel=ylabel, xlabel=f"Condition ({split} split)", title=name.replace("_", " "))
            axis.set_ylim(bottom=0)
            axis.figure.tight_layout()
            axis.figure.savefig(plots / f"{name}_{split}.png", dpi=150)
            plt.close(axis.figure)


def as_markdown_table(rows, columns):
    def fmt(value):
        if value is None or (isinstance(value, float) and not np.isfinite(value)):
            return "unavailable"
        if isinstance(value, float):
            return f"{value:.6g}"
        return str(value).replace("|", "\\|")
    lines = ["| " + " | ".join(columns) + " |", "| " + " | ".join("---" for _ in columns) + " |"]
    lines.extend("| " + " | ".join(fmt(row.get(column)) for column in columns) + " |" for row in rows)
    return "\n".join(lines)


def write_report(config, output, rows, destination):
    host = environment(config)
    source_integrity = verify()
    checkpoint_path = Path("models/weather_moe.pt")
    checkpoint = torch.load(checkpoint_path, map_location="cpu", weights_only=True) if checkpoint_path.is_file() else None
    history_path = Path("models/training_history.json")
    history = json.loads(history_path.read_text()) if history_path.is_file() else []
    manifest_path = Path("models/onnx_manifest.json")
    manifest = json.loads(manifest_path.read_text()) if manifest_path.is_file() else {}
    references = {(r["condition"], r["split"]): r for r in rows if r["mode"] == "baseline"}
    paired = [(r, references[(r["condition"], "test")]) for r in rows
              if r["mode"] == "moe" and r["split"] == "test"
              and (r["condition"], "test") in references
              and r.get("ate_rmse_m") is not None
              and references[(r["condition"], "test")].get("ate_rmse_m") is not None]
    findings = []
    if paired:
        better = sum(m["ate_rmse_m"] < b["ate_rmse_m"] for m, b in paired)
        worse = sum(m["ate_rmse_m"] > b["ate_rmse_m"] for m, b in paired)
        findings = [
            "## Key findings from actual runs", "",
            f"- Held-out ATE improved in {better}/{len(paired)} paired conditions and worsened in {worse}/{len(paired)}. These are single-run observations, not a consistent weather-robustness improvement.",
        ]
        differences = [m["moe_overhead_mean_tracking_ms"] for m, _ in paired if m.get("moe_overhead_mean_tracking_ms") is not None]
        if differences:
            findings.append(f"- Paired mean TrackRGBD latency differences (MoE minus baseline): {min(differences):.3f} to {max(differences):.3f} ms.")
        actual = [r for r in rows if r.get("actual_cpp_execution")]
        findings.append(f"- {len(actual)} actual native runs; {sum(r.get('frames_processed', 0) for r in actual)} RGB-D frame processings across repeated conditions/modes, not that many unique source frames.")
        if actual and all(r.get("tracked_frames_percent") == 100 for r in actual):
            findings.append("- Both versions tracked every frame in these runs. No tracking-coverage improvement is demonstrated by this test.")
        findings.extend([
            "- Full-sequence clean MoE results are **in-sample diagnostics**, because part of that sequence was used in training. Only the contiguous held-out rows are generalization tests.",
            "- The retained checkpoint is a short smoke-validation training run, not a converged production model. No industry-leading or statistically significant result is claimed.", "",
        ])
    sections = [
        "# Test results — weather-adaptive ORB-SLAM2",
        "",
        "This file contains only observed execution results. Missing SLAM trajectories are not replaced with inferred or simulated results.",
        "Unless otherwise stated, retained-evidence paths are relative to `weather-adaptive-orbslam/`.",
        "",
        *findings,
        "## Research benchmark standards",
        "",
        "There is no universal industry-wide SLAM pass/fail accuracy or FPS threshold. This project uses established TUM RGB-D ATE/RPE definitions and the original ORB-SLAM2 algorithms as its comparator. Current native results use explicitly labelled compiler-compatible ports. A comparator that did not execute has no measured accuracy or throughput.",
        "",
        "- ATE: timestamp association within 20 ms, rigid SE(3) alignment, translation errors in metres; **no scale correction** for RGB-D.",
        "- RPE: translation RMSE in metres and rotation RMSE in degrees over 1-second intervals, 10% interval tolerance, overlapping pairs. This is a stated TUM-style fixed-delta protocol, not an interchangeable comparison to papers with different RPE settings.",
        "- Fixed-time RPE uses the standard SE(3) relative-pose equations with explicit timestamp pairing. Its implementation is cross-checked against evo on one-second-sampled unit cases; no silent switch to one-frame drift is made.",
        "- Tracking FPS is 1000 / mean TrackRGBD milliseconds, not the mean of per-frame reciprocal times. Sequence wall FPS includes input I/O, configured replay pacing, asynchronous shutdown and mapping drain; initialization is separately recorded.",
        "- Held-out contiguous test frames are the default. Full-sequence MoE runs include frames used for training and must be labelled in-sample diagnostics. A held-out subsequence must not be compared numerically with a paper's full-sequence result.",
        "- An indoor recorded sequence with image-only corruption is a **synthetic-weather experiment**, not validation of outdoor or real-world weather robustness.",
        "",
        "Authoritative references:",
        "1. [TUM RGB-D evaluation tools and definitions](https://cvg.cit.tum.de/data/datasets/rgbd-dataset/tools)",
        "2. [evo alignment and metric documentation](https://github.com/MichaelGrupp/evo/wiki/Metrics)",
        "3. [ORB-SLAM2 paper, IEEE T-RO 2017](https://arxiv.org/abs/1610.06475)",
        "4. [Original ORB-SLAM2 source](https://github.com/raulmur/ORB_SLAM2)",
        "",
        "Published accuracy numbers are not copied into the measured-results table. No claim of matching or exceeding an industry standard can be made without a successful, protocol-matched SLAM run.",
        "",
        "## Environment and source integrity",
        "",
        f"- Upstream commit: `{source_integrity['commit']}`.",
        f"- Verified unchanged upstream source files: {len(source_integrity['files'])}. Verification uses the pinned upstream archive, not an accidentally inherited parent Git repository.",
        f"- CPU: {host['cpu']}.",
        f"- Python: {host['python']}; PyTorch: {host['pytorch']}; Python OpenCV: {host['python_opencv']}.",
        f"- Python ONNX Runtime: {host['python_onnxruntime']}; native SDK configured: {host['cpp_onnxruntime_sdk']}.",
        f"- Compiler: {host['compiler']}.",
        f"- CUDA available to PyTorch: {host['cuda_available']}; GPU: {host['gpu'] or 'none detected'}.",
        "- Native C++ OpenCV and Pangolin versions must be taken from the build logs, not assumed to match the Python wheel versions.",
        *[f"- Native {mode} build: OpenCV {info.get('OpenCV_version', 'unavailable')}; Pangolin {info.get('Pangolin_version', 'unavailable')}; Eigen {info.get('Eigen3_version', 'unavailable')}."
          for mode, info in host.get("native_build_configuration", {}).items() if info],
        "- The benchmark explicitly uses BGR decoding (`Camera.RGB: 0`) in both modes, matching training and image preparation; intrinsics, distortion, depth scaling and ORB settings are otherwise identical.",
        "- Shared CPU/container timings are not isolated hardware measurements and must not be compared directly with other machines' latency.",
        "- Native experiments use separately labelled compiler-compatible baseline/MoE copies, with the same allocator type correction in both. This is an algorithm-preserving port, not a byte-unmodified upstream executable. Original upstream source remains intact.",
        "- Review `results/compiler_compatibility_baseline.patch` and `results/compiler_compatibility_moe.patch`. Actual run metadata records the source variant, executable hash, and compatibility manifest.",
        "- The driver seeds OpenCV and DUtils from the recorded experiment seed. Asynchronous mapping/loop-closing scheduling is not guaranteed bitwise deterministic.",
        "",
        "## Dataset preparation",
        "",
    ]
    association = Path(config["dataset"]["root"]) / "association.txt"
    if association.is_file():
        count = sum(bool(line.strip()) and not line.startswith("#") for line in association.read_text().splitlines())
        sections.extend([
            f"- Real TUM sequence: `{config['dataset']['sequence']}`; {count} associated RGB-D pairs.",
            "- Conditions: clean, rain, snow, fog, low light/noise, motion blur, rain + low light.",
            "- Original depth images and ground truth are copied/hardlinked without modification.",
            "- Fixed seeds and all degradation parameters are recorded in `configs/experiment.yaml`.",
        ])
    else:
        sections.append("Dataset not prepared; no data-dependent results are claimed.")
    sections.extend(["", "## Actual neural training", ""])
    if checkpoint and history:
        sections.extend([
            f"- Actual execution: {checkpoint['training']['epochs']} epoch(s) on {checkpoint['training']['device']}.",
            f"- Chronologically disjoint source frames: {checkpoint['training']['train_frame_count']} training and {checkpoint['training']['validation_frame_count']} validation.",
            "- Seven deterministic condition variants are generated per selected source frame.",
            "- Shared CNN, learned router, five independent expert heads; gradient-bearing Top-2 fusion loss plus router and ORB-repeatability expert supervision.",
            "- Short runs are smoke validation, not evidence of convergence, robustness improvement, or generalization to real weather.",
            f"- Checkpoint SHA-256: `{host['checkpoint_sha256']}`.",
            "",
            as_markdown_table(history, [
                "epoch", "train_loss", "validation_loss", "train_router_loss",
                "validation_router_loss", "validation_router_top2_label_recall",
            ]),
            "",
            "Router Top-2 label recall measures how many augmentation-supervised expert labels are among the two selected IDs. It is **not SLAM accuracy**.",
        ])
    else:
        sections.append("Training not successfully executed; no training metrics are available.")
    sections.extend(["", "## ONNX export and actual C++ inference", ""])
    if manifest:
        sections.extend([
            f"- PyTorch/ONNX confidence-map maximum absolute parity error: {manifest['maximum_absolute_parity_error']:.9g}.",
            "- Parity input is a fixed-seed tensor; this checks export correctness, not image tracking quality.",
            "- Merged encoder/router, separate encoder and router timing graphs, and five expert ONNX graphs are exported.",
            "- C++ uses split encoder/router graphs to time both stages independently, with the same trained parameters. It invokes exactly two expert sessions per frame.",
            "- CPU is explicitly requested by the current configuration; CUDA requests fail explicitly if that provider is not available.",
        ])
    smoke = output / "frame_logs" / "cpp_inference_smoke.csv"
    if smoke.is_file():
        measured = pd.read_csv(smoke)
        smoke_metadata = Path(str(smoke) + ".metadata.json")
        if smoke_metadata.is_file():
            native = json.loads(smoke_metadata.read_text())
            sections.append(
                f"- Actual standalone native runtime: OpenCV {native['native_opencv']}, "
                f"ONNX Runtime {native['onnxruntime']}, provider {native['execution_provider']}."
            )
            sections.append("- Measurement context: " + native.get("measurement_context", "No idle-machine isolation was enforced for this validation smoke check."))
        sections.extend([
            "",
            f"Native smoke test: {len(measured)} real C++ ONNX inferences on one actual TUM frame, repeated. This is **not a video-sequence or SLAM benchmark**. Cold start is included in the 'all iterations' row.",
            "",
        ])
        smoke_rows = []
        for name, subset in (("all iterations", measured), ("after first iteration", measured.iloc[1:])):
            smoke_rows.append({"sample": name, **latency_statistics(subset["total_moe_ms"], "moe")})
        sections.append(as_markdown_table(smoke_rows, [
            "sample", "moe_mean_ms", "moe_median_ms", "moe_p90_ms", "moe_p95_ms", "moe_p99_ms", "moe_max_ms",
        ]))
        sections.append("")
        sections.append("Raw per-stage measurements and learned selected IDs/weights: `results/frame_logs/cpp_inference_smoke.csv`.")
    else:
        sections.append("Native C++ model inference has not been successfully measured.")
    sections.extend(["", "## Actual SLAM benchmark results", ""])
    sections.append("`blocked` means the required native executable could not be launched; it is not an observed tracking failure. Such rows have no ATE, RPE, SLAM FPS, or tracking-robustness measurement.")
    sections.append("")
    if rows:
        sections.append(as_markdown_table(rows, [
            "mode", "condition", "split", "status", "ate_rmse_m", "rpe_translation_rmse_m_1s",
            "rpe_rotation_rmse_deg_1s", "tracked_frames_percent", "trajectory_coverage_percent",
        ]))
        sections.extend(["", "### Tracking, recovery and feature counts", "",
                         "Map-point match counts are not geometric inlier counts; unavailable inlier flags are not invented.", ""])
        sections.append(as_markdown_table(rows, [
            "mode", "condition", "split", "tracking_loss_events", "successful_relocalizations",
            "keypoints_mean", "tracked_map_points_mean",
        ]))
        sections.extend(["", "### End-to-end tracking latency and memory", "",
                         "Times are milliseconds; peak RAM is MiB. These are TrackRGBD measurements, not standalone neural timings. Wall FPS includes pacing, I/O and shutdown.", ""])
        sections.append(as_markdown_table(rows, [
            "mode", "condition", "split", "tracking_mean_ms", "tracking_median_ms",
            "tracking_p90_ms", "tracking_p95_ms", "tracking_p99_ms", "tracking_max_ms",
            "tracking_fps", "wall_fps", "peak_rss_mib",
        ]))
        moe_rows = [row for row in rows if row["mode"] == "moe"]
        sections.extend(["", "### Measured MoE stages and paired baseline differences", "",
                         "The tracking-time difference includes changes in downstream work and asynchronous scheduling; it is not identical to pure neural inference cost. Positive ATE reduction means lower error than the matching baseline; negative values mean worse error. Single-run differences are not statistical significance.", ""])
        sections.append(as_markdown_table(moe_rows, [
            "condition", "split", "encoder_mean_ms", "router_mean_ms",
            "expert_0_mean_ms", "expert_1_mean_ms", "total_moe_mean_ms",
            "orb_extraction_mean_ms", "moe_overhead_mean_tracking_ms", "ate_reduction_vs_baseline_percent",
        ]))
        sections.extend(["", "### Actual expert selection", "",
                         "Expert-time columns above refer to selected rank 0/1, not fixed expert IDs. This table counts unordered selected pairs; mean sparse fusion weights are zero for experts not selected on a frame. Selection diversity alone does not establish expert specialization.", ""])
        sections.append(as_markdown_table(moe_rows, [
            "condition", "split", "routing_unique_pairs", "routing_dominant_pair",
            "routing_dominant_pair_percent", "expert_0_mean_weight", "expert_1_mean_weight",
            "expert_2_mean_weight", "expert_3_mean_weight", "expert_4_mean_weight",
        ]))
    else:
        sections.append("No SLAM experiment records exist. ATE, RPE, tracking coverage, SLAM FPS and MoE-vs-baseline overhead are unavailable.")
    if not any(row.get("trajectory_status") == "evaluated" for row in rows):
        sections.extend([
            "",
            "**No successfully evaluated ORB-SLAM2 trajectory is available. There is no measured evidence yet that the MoE improves tracking accuracy, robustness or end-to-end SLAM latency.**",
        ])
    errors = [f"- `{row['mode']} / {row['condition']}`: {row.get('error', row.get('trajectory_error', 'unknown failure'))}"
              for row in rows if row.get("status") != "completed"]
    sections.extend(["", "## Failures, incomplete work and limitations", ""])
    evidence_root = Path("../generated-artifacts/logs")
    for label, filename in (
        ("Latest baseline native-build diagnostic", "baseline_build.log"),
        ("User-approved compiler-compatible baseline build", "baseline_compat_build.log"),
        ("Untouched SLAM core: direct compiler diagnostic", "baseline_core_diagnostic.log"),
        ("Latest MoE native-build diagnostic", "moe_build.log"),
    ):
        path = evidence_root / filename
        if path.is_file():
            lines = path.read_text(errors="replace").splitlines()
            sections.extend([f"### {label}", "", "```text", *lines[-24:], "```", ""])
    tests_log = evidence_root / "invariant_tests.log"
    if tests_log.is_file():
        sections.extend(["### Research-invariant test evidence", "", "```text",
                         *tests_log.read_text(errors="replace").splitlines()[-5:], "```", ""])
    sections.extend(errors or ["- See native build and experiment metadata for current verification status."])
    sections.extend([
        "- Original upstream CMake requests OpenCV 2/3; the default Replit native package is OpenCV 4. A minimal OpenCV 3.4.20 dependency build succeeded. The expanded legacy-module rebuild was stopped once the direct compiler diagnostic established an unrelated upstream allocator type error.",
        "- GCC 16.2 rejects the pristine loop-closing map allocator: its pair uses `const KeyFrame*` instead of the map's `KeyFrame* const` key type. The user approved identical compile-only corrections in separate baseline/MoE copies. Original source remains intact; whether those copies executed successfully is shown by the actual run statuses above.",
        "- The direct compiler diagnostic supplied matching OpenCV 3.4.20 source headers for unused legacy umbrella declarations, discovered GLEW include paths, and force-included POSIX `unistd.h` through build flags. These do not change original tracking or mapping source.",
        "- The original System API does not expose geometric inlier flags; the frame-log `inliers` field remains empty rather than being fabricated from matched map-point counts.",
        "- The untouched baseline has no internal ORB stage timer. Its overall TrackRGBD latency is measured by the same C++ harness; unmeasured internal-stage fields remain empty.",
        "- Camera hardware is unavailable; no live-camera result is claimed.",
        "- No dense reconstruction, PSNR, SSIM, LPIPS, 3D Gaussian Splatting or Information Bottleneck result is claimed.",
        "- The Docker environment and notebook are executable source deliverables, but they are unverified until their commands actually complete.",
        "",
        "## Retained evidence",
        "",
        "- `results/summary.csv`: latest recorded run per mode, condition and split; unavailable metrics stay empty.",
        "- `results/run_metadata/`, `results/raw_runs/`: every run attempt and original command/output.",
        "- `results/frame_logs/`, `results/trajectories/`, `results/plots/`: generated only from actual executions.",
        "- `models/training_history.json`, `models/training_config.yaml`, `models/onnx_manifest.json`: training/export provenance.",
        "- `upstream_manifest.json`, `results/integration.patch`: original-source integrity and explicit integration changes.",
        "- `../generated-artifacts/logs/`: dependency compilation, dataset preparation, training and native inference logs.",
        "",
        "Generated datasets, native dependencies and compiled outputs are retained locally but excluded from Git. Small summaries and provenance are retained as project source. Archive or copy the generated evidence before deleting the project.",
        "",
    ])
    report = "\n".join(sections)
    destination.write_text(report)
    (output / "report.md").write_text(report)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", type=Path, default=Path("configs/experiment.yaml"))
    parser.add_argument("--test-results", type=Path, default=Path("../test_results.md"))
    args = parser.parse_args()
    config = yaml.safe_load(args.config.read_text())
    output = Path(config["benchmark"]["output_root"])
    plots = output / "plots"
    plots.mkdir(parents=True, exist_ok=True)
    latest = {}
    for metadata in sorted((output / "run_metadata").glob("*.json")):
        record = json.loads(metadata.read_text())
        latest[(record["mode"], record["condition"], record["split"])] = record
    rows = []
    for record in latest.values():
        row = {key: record.get(key) for key in ("run_id", "mode", "condition", "split", "source_variant", "actual_cpp_execution", "status", "error")}
        frame_log = Path(record["frame_log"])
        if frame_log.is_file():
            log = pd.read_csv(frame_log)
            if len(log):
                row.update(latency_statistics(log["tracking_ms"]))
                row["tracking_fps"] = 1000 / row["tracking_mean_ms"] if row["tracking_mean_ms"] > 0 else None
                row["tracked_frames_percent"] = 100 * float((log["pose_valid"] == 1).mean())
                previous = log["tracking_state"].shift(1)
                row["tracking_loss_events"] = int(((previous == 2) & (log["tracking_state"] == 3)).sum())
                row["successful_relocalizations"] = int(((previous == 3) & (log["tracking_state"] == 2)).sum())
                row["keypoints_mean"] = float(log["keypoints"].mean())
                row["tracked_map_points_mean"] = float(log["tracked_map_points"].mean())
                if record["mode"] == "moe" and log["expert_0"].notna().all() and log["expert_1"].notna().all():
                    pairs = [tuple(sorted((int(a), int(b)))) for a, b in zip(log.expert_0, log.expert_1)]
                    counts = pd.Series(pairs, dtype=object).value_counts()
                    row["routing_unique_pairs"] = len(counts)
                    row["routing_dominant_pair"] = "+".join(map(str, counts.index[0]))
                    row["routing_dominant_pair_percent"] = 100 * int(counts.iloc[0]) / len(log)
                    for expert in range(5):
                        weights = sum(log[f"weight_{rank}"].where(log[f"expert_{rank}"] == expert, 0) for rank in (0, 1))
                        row[f"expert_{expert}_mean_weight"] = float(weights.mean())
                for stage in ("encoder_ms", "router_ms", "expert_0_ms", "expert_1_ms", "total_moe_ms", "orb_extraction_ms"):
                    if stage in log and log[stage].notna().any():
                        row.update(latency_statistics(log[stage], stage.removesuffix("_ms")))
                plot_frame_series(log, record["run_id"], plots)
        execution = record.get("execution", {})
        if "frame_count" in execution:
            row["frames_processed"] = execution["frame_count"]
        if execution.get("sequence_wall_seconds_including_shutdown", 0) > 0:
            row["wall_fps"] = execution["frame_count"] / execution["sequence_wall_seconds_including_shutdown"]
            row["peak_rss_kib"] = execution.get("peak_rss_kib")
            if row["peak_rss_kib"] is not None:
                row["peak_rss_mib"] = row["peak_rss_kib"] / 1024
        if record.get("expected_frames", 0) > 0:
            trajectory_result, trajectories = evaluate_trajectory(
                record["groundtruth"], record["trajectory"], record["expected_frames"],
                config["dataset"]["association_max_delta"],
            )
            row.update(trajectory_result)
            if trajectories:
                figure, axis = plt.subplots(figsize=(6, 6))
                for color, name, trajectory in zip(COLORS, ("ground truth", "estimate"), trajectories):
                    axis.plot(trajectory.positions_xyz[:, 0], trajectory.positions_xyz[:, 2], color=color, label=name)
                axis.set(xlabel="x (m)", ylabel="z (m)", title="Rigidly aligned RGB-D trajectory")
                axis.axis("equal")
                axis.legend()
                figure.tight_layout()
                figure.savefig(plots / f"{record['run_id']}_trajectory.png", dpi=150)
                plt.close(figure)
        rows.append(row)
    baseline = {(row["condition"], row["split"]): row for row in rows if row["mode"] == "baseline"}
    for row in rows:
        reference = baseline.get((row["condition"], row["split"]))
        if row["mode"] == "moe" and reference and row.get("tracking_mean_ms") is not None and reference.get("tracking_mean_ms") is not None:
            row["moe_overhead_mean_tracking_ms"] = row["tracking_mean_ms"] - reference["tracking_mean_ms"]
        if row["mode"] == "moe" and reference and row.get("ate_rmse_m") is not None and reference.get("ate_rmse_m", 0) > 0:
            row["ate_reduction_vs_baseline_percent"] = 100 * (reference["ate_rmse_m"] - row["ate_rmse_m"]) / reference["ate_rmse_m"]
    summary = pd.DataFrame(rows)
    if summary.empty:
        summary = pd.DataFrame(columns=["mode", "condition", "split", "status", "ate_rmse_m", "tracking_mean_ms"])
    for column in (
        "ate_rmse_m", "ate_mean_m", "ate_median_m", "ate_max_m",
        "rpe_translation_rmse_m_1s", "rpe_rotation_rmse_deg_1s",
        "tracked_frames_percent", "trajectory_coverage_percent",
        "tracking_loss_events", "successful_relocalizations",
        "tracking_mean_ms", "tracking_median_ms", "tracking_p90_ms",
        "tracking_p95_ms", "tracking_p99_ms", "tracking_max_ms",
        "tracking_fps", "wall_fps", "peak_rss_kib", "moe_overhead_mean_tracking_ms",
    ):
        if column not in summary:
            summary[column] = np.nan
    summary.to_csv(output / "summary.csv", index=False)
    plot_training(Path("models/training_history.json"), plots)
    comparison_plots(summary, plots)
    write_report(config, output, rows, args.test_results)
    print(f"Saved {args.test_results}, {output / 'report.md'}, {output / 'summary.csv'}")
    print("Only actually recorded data is plotted. Missing experiments produce no comparison bars.")


if __name__ == "__main__":
    main()
