#!/usr/bin/env python3
"""Verify vendored upstream sources, even when a host removes nested Git metadata."""
import argparse
import hashlib
import json
import tarfile
import urllib.request
from pathlib import Path

COMMIT = "f2e6f51cdc8d067655d90a78c06261378e07e8f3"


def verify(source=Path("ORB_SLAM2"), manifest=Path("upstream_manifest.json")):
    source, manifest = Path(source), Path(manifest)
    if not manifest.exists():
        cache = Path("../generated-artifacts/dependencies")
        cache.mkdir(parents=True, exist_ok=True)
        archive = cache / f"orbslam2-{COMMIT}.tar.gz"
        if not archive.exists():
            urllib.request.urlretrieve(
                f"https://codeload.github.com/raulmur/ORB_SLAM2/tar.gz/{COMMIT}", archive
            )
        hashes = {}
        with tarfile.open(archive) as tar:
            for member in tar.getmembers():
                parts = Path(member.name).parts
                if not member.isfile() or len(parts) < 2:
                    continue
                relative = Path(*parts[1:])
                if relative.suffix not in (".cc", ".cpp", ".h", ".hpp", ".yaml") and relative.name != "CMakeLists.txt":
                    continue
                data = tar.extractfile(member).read()
                hashes[str(relative)] = hashlib.sha256(data).hexdigest()
        manifest.write_text(json.dumps({
            "repository": "https://github.com/raulmur/ORB_SLAM2",
            "commit": COMMIT, "files": hashes,
        }, indent=2) + "\n")
    content = json.loads(manifest.read_text())
    if content["commit"] != COMMIT:
        raise RuntimeError("Upstream manifest references an unexpected commit")
    for relative, expected in content["files"].items():
        path = source / relative
        if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            raise RuntimeError(f"Untouched upstream integrity check failed: {path}")
    return content


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path, default=Path("ORB_SLAM2"))
    args = parser.parse_args()
    manifest = verify(args.source)
    print(f"Verified {len(manifest['files'])} upstream source files at {manifest['commit']}")


if __name__ == "__main__":
    main()
