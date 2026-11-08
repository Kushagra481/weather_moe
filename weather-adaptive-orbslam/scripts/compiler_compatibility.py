"""Identical compiler-only ports in separate copies; pristine source is never edited."""
import argparse
import difflib
import hashlib
import json
import shutil
from pathlib import Path

from scripts.verify_upstream import verify

OLD = "Eigen::aligned_allocator<std::pair<const KeyFrame*, g2o::Sim3> >"
NEW = "Eigen::aligned_allocator<std::pair<KeyFrame* const, g2o::Sim3> >"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=("baseline", "moe"), required=True)
    args = parser.parse_args()
    pristine = Path("ORB_SLAM2")
    upstream = verify(pristine)
    destination = Path("ORB_SLAM2_baseline_compat" if args.mode == "baseline" else "ORB_SLAM2_moe")
    if not destination.exists():
        if args.mode == "moe":
            raise FileNotFoundError("Generate the MoE integration before applying compiler compatibility")
        shutil.copytree(pristine, destination, ignore=shutil.ignore_patterns(
            ".git", "build", "lib", "ORBvoc.txt", "*.so", "__pycache__"))
    target = destination / "include/LoopClosing.h"
    text = target.read_text()
    original = (pristine / "include/LoopClosing.h").read_text()
    if OLD in text:
        if text.count(OLD) != 1:
            raise RuntimeError("Unexpected allocator integration point")
        text = text.replace(OLD, NEW)
        target.write_text(text)
    elif NEW not in text:
        raise RuntimeError("Neither the pinned original nor the known compiler-only correction was found")
    diff = "".join(difflib.unified_diff(
        original.splitlines(True), text.splitlines(True),
        fromfile="upstream/include/LoopClosing.h",
        tofile=f"{args.mode}_compiler_compat/include/LoopClosing.h",
    ))
    result = Path("results")
    result.mkdir(exist_ok=True)
    (result / f"compiler_compatibility_{args.mode}.patch").write_text(diff)
    manifest = {
        "source_variant": "compiler_compatibility",
        "upstream_commit": upstream["commit"],
        "algorithm_changes": False,
        "correction": "Allocator value_type uses a const pointer key, not a pointer to const KeyFrame",
        "patch_sha256": hashlib.sha256(diff.encode()).hexdigest(),
        "modified_file": "include/LoopClosing.h",
        "modified_sha256": hashlib.sha256(target.read_bytes()).hexdigest(),
    }
    (destination / ".compiler_compatibility.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(f"{args.mode}: explicit compiler-compatible copy at {destination}; pristine source unchanged")


if __name__ == "__main__":
    main()
