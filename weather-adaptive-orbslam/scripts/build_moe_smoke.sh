#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
ORT_ROOT="${ONNXRUNTIME_ROOT:-$(pwd)/../generated-artifacts/dependencies/onnxruntime-linux-x64-1.23.2}"
OUTPUT="$(pwd)/../generated-artifacts/bin"
mkdir -p "$OUTPUT"
if pkg-config --exists opencv4; then OPENCV_PACKAGE=opencv4; else OPENCV_PACKAGE=opencv; fi
g++ -std=c++17 -O2 cpp/WeatherMoE.cc cpp/moe_smoke.cc -Icpp -I"$ORT_ROOT/include" \
  $(pkg-config --cflags "$OPENCV_PACKAGE") -L"$ORT_ROOT/lib" -lonnxruntime \
  $(pkg-config --libs "$OPENCV_PACKAGE") -Wl,-rpath,"$ORT_ROOT/lib" -o "$OUTPUT/moe_smoke"
echo "$OUTPUT/moe_smoke"
