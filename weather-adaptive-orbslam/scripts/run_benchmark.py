#!/usr/bin/env python3
"""Run actual C++ binaries; preserve failed attempts and never create replacement poses."""
import argparse
import hashlib
import json
import re
import os
import platform
import random
import shutil
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path

import cv2
import onnxruntime
import torch
import yaml

from moe.dataset import frame_ranges
from scripts.verify_upstream import COMMIT


def file_hash(path: Path):
    return hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else None


def frozen_artifacts(config):
    return {
        "checkpoint_sha256": file_hash(Path("models/weather_moe.pt")),
        "onnx_hashes": {str(p): file_hash(p) for p in sorted(Path("models").glob("*.onnx"))},
        "binary_hashes": {
            mode: file_hash(Path(config["benchmark"][f"{mode}_executable"]))
            for mode in ("baseline", "moe")
        },
    }


def verify_frozen_artifacts(config, expected):
    if frozen_artifacts(config) != expected:
        raise RuntimeError("Pinned checkpoint, ONNX graphs or native executable changed; refusing to mix builds")


def repetition_schedule(conditions, modes, repetitions, seed):
    """Randomize adjacent mode pairs, not frames; balance first position per condition."""
    if repetitions < 5:
        raise ValueError("Repeated benchmarks require at least five repetitions")
    rng = random.Random(seed)
    orders = {}
    for condition in conditions:
        first = rng.randrange(2)
        flags = [(index + first) % 2 for index in range(repetitions)]
        rng.shuffle(flags)
        orders[condition] = flags
    schedule = []
    for repetition in range(repetitions):
        shuffled = list(conditions)
        rng.shuffle(shuffled)
        for condition in shuffled:
            order = list(modes)
            if len(order) == 2 and orders[condition][repetition]:
                order.reverse()
            for position, mode in enumerate(order):
                schedule.append({
                    "condition": condition, "mode": mode, "repetition": repetition + 1,
                    "run_seed": seed + repetition, "mode_order": order,
                    "position_in_pair": position + 1, "execution_index": len(schedule) + 1,
                })
    return schedule


def selected_association(rows, split, config, max_frames):
    if split == "test":
        start, stop = frame_ranges(
            len(rows), config["dataset"]["split"]["train_end"],
            config["dataset"]["split"]["validation_end"],
        )["test"]
        rows = rows[start:stop]
    if max_frames > 0:
        rows = rows[:max_frames]
    timestamps = [float(row.split()[0]) for row in rows]
    if not timestamps or any(b <= a for a, b in zip(timestamps, timestamps[1:])):
        raise ValueError("Association must contain nonempty, strictly chronological frames")
    return rows


def planned_record(output, experiment_id, entry, split, host, frozen, args, benchmark):
    mode, condition = entry["mode"], entry["condition"]
    run_id = f"{experiment_id}_r{entry['repetition']:02d}_{mode}_{condition}_{split}"
    sequence = (args.sequence_root / condition).resolve()
    compatibility = Path("ORB_SLAM2_baseline_compat" if mode == "baseline" else "ORB_SLAM2_moe") / ".compiler_compatibility.json"
    record = {
        "run_id": run_id, "mode": mode, "condition": condition,
        "split": split, "environment": host, "status": "not_started",
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "sequence": str(sequence), "groundtruth": str(sequence / "groundtruth.txt"),
        "run_directory": str(output / "raw_runs" / run_id),
        "frame_log": str(output / "frame_logs" / f"{run_id}.csv"),
        "trajectory": str(output / "trajectories" / f"{run_id}.txt"),
        "execution_provider": benchmark["onnx_execution_provider"] if mode == "moe" else None,
        "actual_cpp_execution": False,
        "experiment_id": experiment_id, "schedule_seed": args.seed if args.seed is not None else host["config"]["project"]["seed"],
        "repetitions_planned": args.repetitions, **entry,
        "pair_id": f"{experiment_id}_{condition}_{split}_r{entry['repetition']:02d}",
        "frozen_artifacts": frozen, "binary_sha256": frozen["binary_hashes"][mode],
        "evaluation_scope": "in-sample diagnostic" if split == "full" and mode == "moe" else (
            "full-sequence comparator" if split == "full" else "held-out test"),
        "source_variant": "compiler_compatibility" if compatibility.is_file() else (
            "unmodified_upstream" if mode == "baseline" else "moe_integration"),
    }
    if compatibility.is_file():
        record["compiler_compatibility"] = json.loads(compatibility.read_text())
    return record


def environment(config):
    cpu = "unknown"
    if Path("/proc/cpuinfo").exists():
        for line in Path("/proc/cpuinfo").read_text().splitlines():
            if line.startswith("model name"):
                cpu = line.split(":", 1)[1].strip()
                break
    compiler = subprocess.run(["g++", "--version"], text=True, capture_output=True)
    native = {}
    for mode in ("baseline", "moe"):
        executable = Path(config["benchmark"][f"{mode}_executable"])
        cache = executable.parent / "CMakeCache.txt"
        values = {}
        if cache.is_file():
            wanted = {"OpenCV_DIR", "Pangolin_DIR", "Eigen3_DIR", "CMAKE_CXX_COMPILER", "CMAKE_CXX_STANDARD", "CMAKE_CXX_FLAGS"}
            for line in cache.read_text(errors="replace").splitlines():
                if "=" in line and ":" in line and not line.startswith(("#", "//")):
                    key = line.split(":", 1)[0]
                    if key in wanted:
                        values[key] = line.split("=", 1)[1]
            for package, filename in (
                ("Pangolin", "PangolinConfigVersion.cmake"),
                ("OpenCV", "OpenCVConfig-version.cmake"),
                ("Eigen3", "Eigen3ConfigVersion.cmake"),
            ):
                version_path = Path(values.get(f"{package}_DIR", "/unavailable")) / filename
                if version_path.is_file():
                    match = re.search(r'PACKAGE_VERSION\s+"?([0-9]+(?:\.[0-9]+)+)', version_path.read_text())
                    if match:
                        values[f"{package}_version"] = match.group(1)
        native[mode] = values
    return {
        "upstream_commit": COMMIT,
        "python": platform.python_version(),
        "pytorch": torch.__version__,
        "python_opencv": cv2.__version__,
        "python_onnxruntime": onnxruntime.__version__,
        "cpp_onnxruntime_sdk": os.getenv("ONNXRUNTIME_VERSION", "1.23.2"),
        "compiler": compiler.stdout.splitlines()[0] if compiler.returncode == 0 else None,
        "cpu": cpu,
        "cuda_available": torch.cuda.is_available(),
        "gpu": torch.cuda.get_device_name(0) if torch.cuda.is_available() else None,
        "checkpoint_sha256": file_hash(Path("models/weather_moe.pt")),
        "onnx_hashes": {str(p): file_hash(p) for p in Path("models").glob("*.onnx")},
        "config": config,
        "native_build_configuration": native,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", type=Path, default=Path("configs/experiment.yaml"))
    parser.add_argument("--mode", choices=["baseline", "moe", "both"], default="both")
    parser.add_argument("--conditions", nargs="+")
    parser.add_argument("--split", choices=["test", "full"])
    parser.add_argument("--sequence-root", type=Path, default=Path("data/synthetic"))
    parser.add_argument("--max-frames", type=int)
    parser.add_argument("--repetitions", type=int, default=6)
    parser.add_argument("--seed", type=int, help="Schedule seed; paired native seeds are seed + repetition index")
    parser.add_argument("--hash-lock", type=Path, default=Path("results/repetition_hash_lock.json"))
    args = parser.parse_args()
    config = yaml.safe_load(args.config.read_text())
    benchmark = config["benchmark"]
    split = args.split or benchmark["split"]
    conditions = args.conditions or benchmark["run_conditions"]
    modes = ["baseline", "moe"] if args.mode == "both" else [args.mode]
    seed = args.seed if args.seed is not None else config["project"]["seed"]
    if not 0 <= seed <= 2**31 - args.repetitions:
        parser.error("seed and repetitions must fit positive native 32-bit seeds")
    if len(set(conditions)) != len(conditions):
        parser.error("Duplicate conditions are not allowed")
    schedule = repetition_schedule(conditions, modes, args.repetitions, seed)
    output = Path(benchmark["output_root"]).resolve()
    for subdirectory in ("frame_logs", "trajectories", "run_metadata", "raw_runs"):
        (output / subdirectory).mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    host = environment(config)
    frozen = frozen_artifacts(config)
    if args.hash_lock.exists():
        frozen = json.loads(args.hash_lock.read_text())
        verify_frozen_artifacts(config, frozen)
    else:
        # Refuse accidental retraining/rebuilding relative to retained successful evidence.
        for metadata in (output / "run_metadata").glob("*.json"):
            previous = json.loads(metadata.read_text())
            if previous.get("status") == "completed" and previous.get("actual_cpp_execution"):
                if previous.get("binary_sha256") != frozen["binary_hashes"][previous["mode"]]:
                    raise RuntimeError(f"Executable differs from retained measurement {metadata}")
                prior_host = previous["environment"]
                if (prior_host["checkpoint_sha256"] != frozen["checkpoint_sha256"]
                        or prior_host["onnx_hashes"] != frozen["onnx_hashes"]):
                    raise RuntimeError(f"Model differs from retained measurement {metadata}")
        if not frozen["checkpoint_sha256"] or not all(frozen["binary_hashes"].values()) or not frozen["onnx_hashes"]:
            raise FileNotFoundError("Repeated native benchmark requires both binaries and the retained checkpoint/ONNX files")
        args.hash_lock.parent.mkdir(parents=True, exist_ok=True)
        args.hash_lock.write_text(json.dumps(frozen, indent=2) + "\n")
    (output / f"schedule_{timestamp}.json").write_text(json.dumps({
        "experiment_id": timestamp, "schedule_seed": seed, "repetitions": args.repetitions,
        "frozen_artifacts": frozen, "schedule": schedule,
    }, indent=2) + "\n")
    # Persist even unlaunched attempts if the experiment is interrupted.
    planned = []
    for entry in schedule:
        record = planned_record(output, timestamp, entry, split, host, frozen, args, benchmark)
        planned.append(record)
        (output / "run_metadata" / f"{record['run_id']}.json").write_text(json.dumps(record, indent=2) + "\n")
    errors = []
    for record in planned:
        condition, mode, run_id = record["condition"], record["mode"], record["run_id"]
        run_dir = Path(record["run_directory"])
        run_dir.mkdir(parents=True)
        sequence = Path(record["sequence"])
        executable = Path(benchmark[f"{mode}_executable"]).resolve()
        metadata_path = output / "run_metadata" / f"{run_id}.json"
        try:
            verify_frozen_artifacts(config, frozen)
            if not executable.is_file():
                raise FileNotFoundError(f"Actual C++ binary is unavailable: {executable}")
            original_rows = [
                line for line in (sequence / "association.txt").read_text().splitlines()
                if line.strip() and not line.startswith("#")
            ]
            max_frames = args.max_frames if args.max_frames is not None else benchmark["max_frames"]
            selected_rows = selected_association(original_rows, split, config, max_frames)
            association = run_dir / "association.txt"
            association.write_text("\n".join(selected_rows) + "\n")
            record["association_sha256"] = file_hash(association)
            record["expected_frames"] = len(selected_rows)
            settings = run_dir / "camera.yaml"
            contents = Path("ORB_SLAM2/Examples/RGB-D/TUM1.yaml").read_text()
            # imread returns BGR. Both modes use the same correct input contract;
            # intrinsics, distortion, depth scale and ORB settings remain identical.
            contents = re.sub(
                r"(?m)^Camera\.RGB:\s*\d+",
                f'Camera.RGB: {int(benchmark["camera_rgb_flag"])}',
                contents,
            )
            if mode == "moe":
                contents += (
                    "\nWeatherMoE.Enable: 1\n"
                    f'WeatherMoE.ModelDirectory: "{Path("models").resolve()}"\n'
                    f'WeatherMoE.InputWidth: {config["model"]["input_width"]}\n'
                    f'WeatherMoE.InputHeight: {config["model"]["input_height"]}\n'
                    f'WeatherMoE.ConfidenceThreshold: {config["model"]["confidence_threshold"]}\n'
                    f'WeatherMoE.ExecutionProvider: "{benchmark["onnx_execution_provider"]}"\n'
                )
            settings.write_text(contents)
            # Shared protocol excludes only mode-specific neural settings.
            protocol = {
                "association_sha256": record["association_sha256"],
                "sequence": str(sequence), "split": split, "max_frames": max_frames,
                "benchmark": benchmark, "model": config["model"],
                "camera_template_sha256": file_hash(Path("ORB_SLAM2/Examples/RGB-D/TUM1.yaml")),
                "vocabulary_sha256": file_hash(Path("ORB_SLAM2/Vocabulary/ORBvoc.txt")),
            }
            record["protocol_sha256"] = hashlib.sha256(json.dumps(protocol, sort_keys=True).encode()).hexdigest()
            command = [
                str(executable), str(Path("ORB_SLAM2/Vocabulary/ORBvoc.txt").resolve()),
                str(settings), str(sequence), str(association), str(run_dir),
                "0", "1" if benchmark["realtime_replay"] else "0", str(record["run_seed"]),
            ]
            record["command"] = command
            record["binary_sha256"] = file_hash(executable)
            record["status"] = "running"
            record["started_utc"] = datetime.now(timezone.utc).isoformat()
            metadata_path.write_text(json.dumps(record, indent=2) + "\n")
            started = time.perf_counter()
            with (run_dir / "stdout_stderr.log").open("w") as log:
                process = subprocess.run(command, stdout=log, stderr=subprocess.STDOUT)
            record["actual_cpp_execution"] = True
            record["subprocess_wall_seconds_including_initialization"] = time.perf_counter() - started
            record["exit_code"] = process.returncode
            record["status"] = "completed" if process.returncode == 0 else "failed"
            for source, destination in (
                (run_dir / "frames.csv", Path(record["frame_log"])),
                (run_dir / "CameraTrajectory.txt", Path(record["trajectory"])),
            ):
                if source.exists():
                    shutil.copy2(source, destination)
            execution_path = run_dir / "execution.json"
            if execution_path.exists():
                record["execution"] = json.loads(execution_path.read_text())
                if record["execution"].get("random_seed") != record["run_seed"]:
                    raise RuntimeError("Native execution seed does not match the scheduled paired seed")
            verify_frozen_artifacts(config, frozen)
            record["verified_frozen_artifacts_after_execution"] = True
            if process.returncode != 0:
                raise RuntimeError(f"C++ process exited {process.returncode}; see {run_dir / 'stdout_stderr.log'}")
        except Exception as error:
            record["status"] = "blocked" if isinstance(error, FileNotFoundError) else "failed"
            record["error"] = f"{type(error).__name__}: {error}"
            errors.append(record["error"])
        record["finished_utc"] = datetime.now(timezone.utc).isoformat()
        metadata_path.write_text(json.dumps(record, indent=2) + "\n")
        print(f"{record['execution_index']}/{len(schedule)} r{record['repetition']} {mode} / {condition} / {split}: {record['status']}", flush=True)
    if errors:
        raise SystemExit("\n".join(errors))


if __name__ == "__main__":
    main()
