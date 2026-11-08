#!/usr/bin/env python3
"""Run actual C++ binaries; preserve failed attempts and never create replacement poses."""
import argparse
import hashlib
import json
import re
import os
import platform
import re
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
    args = parser.parse_args()
    config = yaml.safe_load(args.config.read_text())
    benchmark = config["benchmark"]
    split = args.split or benchmark["split"]
    conditions = args.conditions or benchmark["run_conditions"]
    modes = ["baseline", "moe"] if args.mode == "both" else [args.mode]
    output = Path(benchmark["output_root"]).resolve()
    for subdirectory in ("frame_logs", "trajectories", "run_metadata", "raw_runs"):
        (output / subdirectory).mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    host = environment(config)
    errors = []
    for condition in conditions:
        for mode in modes:
            run_id = f"{timestamp}_{mode}_{condition}_{split}"
            run_dir = output / "raw_runs" / run_id
            run_dir.mkdir(parents=True)
            sequence = (args.sequence_root / condition).resolve()
            executable = Path(benchmark[f"{mode}_executable"]).resolve()
            record = {
                "run_id": run_id, "mode": mode, "condition": condition,
                "split": split, "environment": host, "status": "not_started",
                "created_utc": datetime.now(timezone.utc).isoformat(),
                "sequence": str(sequence),
                "groundtruth": str(sequence / "groundtruth.txt"),
                "run_directory": str(run_dir),
                "frame_log": str(output / "frame_logs" / f"{run_id}.csv"),
                "trajectory": str(output / "trajectories" / f"{run_id}.txt"),
                "execution_provider": benchmark["onnx_execution_provider"] if mode == "moe" else None,
                "actual_cpp_execution": False,
            }
            compatibility = Path("ORB_SLAM2_baseline_compat" if mode == "baseline" else "ORB_SLAM2_moe") / ".compiler_compatibility.json"
            record["source_variant"] = "compiler_compatibility" if compatibility.is_file() else ("unmodified_upstream" if mode == "baseline" else "moe_integration")
            if compatibility.is_file():
                record["compiler_compatibility"] = json.loads(compatibility.read_text())
            try:
                if not executable.is_file():
                    raise FileNotFoundError(f"Actual C++ binary is unavailable: {executable}")
                original_rows = [
                    line for line in (sequence / "association.txt").read_text().splitlines()
                    if line.strip() and not line.startswith("#")
                ]
                if split == "test":
                    start, stop = frame_ranges(
                        len(original_rows),
                        config["dataset"]["split"]["train_end"],
                        config["dataset"]["split"]["validation_end"],
                    )["test"]
                    selected_rows = original_rows[start:stop]
                else:
                    selected_rows = original_rows
                max_frames = args.max_frames if args.max_frames is not None else benchmark["max_frames"]
                if max_frames > 0:
                    selected_rows = selected_rows[:max_frames]
                association = run_dir / "association.txt"
                association.write_text("\n".join(selected_rows) + "\n")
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
                command = [
                    str(executable), str(Path("ORB_SLAM2/Vocabulary/ORBvoc.txt").resolve()),
                    str(settings), str(sequence), str(association), str(run_dir),
                    "0", "1" if benchmark["realtime_replay"] else "0", str(config["project"]["seed"]),
                ]
                record["command"] = command
                record["binary_sha256"] = file_hash(executable)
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
                if process.returncode != 0:
                    raise RuntimeError(f"C++ process exited {process.returncode}; see {run_dir / 'stdout_stderr.log'}")
            except Exception as error:
                record["status"] = "blocked" if isinstance(error, FileNotFoundError) else "failed"
                record["error"] = f"{type(error).__name__}: {error}"
                errors.append(record["error"])
            (output / "run_metadata" / f"{run_id}.json").write_text(
                json.dumps(record, indent=2) + "\n"
            )
            print(f"{mode} / {condition} / {split}: {record['status']}", flush=True)
    if errors:
        raise SystemExit("\n".join(errors))


if __name__ == "__main__":
    main()
