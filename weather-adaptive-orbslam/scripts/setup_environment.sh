#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
if [[ "${1:-}" != "--verify-only" ]]; then
  python3 -m pip install -r requirements.txt
  SDK_VERSION="${ONNXRUNTIME_VERSION:-1.23.2}"
  DEPENDENCIES="$(pwd)/../generated-artifacts/dependencies"
  mkdir -p "$DEPENDENCIES"
  if [[ ! -d "$DEPENDENCIES/onnxruntime-linux-x64-${SDK_VERSION}" ]]; then
    curl -fL --retry 2 \
      "https://github.com/microsoft/onnxruntime/releases/download/v${SDK_VERSION}/onnxruntime-linux-x64-${SDK_VERSION}.tgz" \
      -o "$DEPENDENCIES/onnxruntime.tgz"
    tar -xzf "$DEPENDENCIES/onnxruntime.tgz" -C "$DEPENDENCIES"
  fi
fi
for tool in python3 cmake g++ git pkg-config; do
  command -v "$tool" || { echo "Missing tool: $tool" >&2; exit 1; }
done
python3 - <<'PY'
import platform, cv2, torch, onnx, onnxruntime
print("Python", platform.python_version())
print("PyTorch", torch.__version__, "CUDA", torch.cuda.is_available())
print("Python OpenCV", cv2.__version__, "ONNX", onnx.__version__, "Python ORT", onnxruntime.__version__)
PY
echo "C++ ORB-SLAM2 needs OpenCV 3.x, Eigen >=3.1, and compatible Pangolin development libraries."
echo "Pass OpenCV_DIR, EIGEN3_INCLUDE_DIR, Pangolin_DIR and ONNXRUNTIME_ROOT if installed outside standard prefixes."
