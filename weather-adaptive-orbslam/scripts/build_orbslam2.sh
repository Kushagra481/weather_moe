#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
MODE="${1:-baseline}"
JOBS="${JOBS:-2}"
if [[ "$MODE" != "baseline" && "$MODE" != "moe" ]]; then
  echo "Usage: bash scripts/build_orbslam2.sh [baseline|moe]" >&2
  exit 2
fi
UPSTREAM_COMMIT=f2e6f51cdc8d067655d90a78c06261378e07e8f3
if [[ ! -d ORB_SLAM2 ]]; then
  git clone https://github.com/raulmur/ORB_SLAM2.git ORB_SLAM2
  git -C ORB_SLAM2 checkout "$UPSTREAM_COMMIT"
fi
python3 -m scripts.verify_upstream
SOURCE="$(pwd)/ORB_SLAM2"
MOE_CMAKE=OFF
if [[ "$MODE" == "moe" ]]; then
  if [[ ! -d ORB_SLAM2_moe ]]; then python3 -m scripts.patch_orbslam2; fi
  SOURCE="$(pwd)/ORB_SLAM2_moe"
  MOE_CMAKE=ON
fi
COMPILER_COMPATIBILITY="${COMPILER_COMPATIBILITY:-1}"
CORE_TARGET=ORB_SLAM2
if [[ "$COMPILER_COMPATIBILITY" == 1 ]]; then
  python3 -m scripts.compiler_compatibility --mode "$MODE"
  if [[ "$MODE" == baseline ]]; then
    SOURCE="$(pwd)/ORB_SLAM2_baseline_compat"
    CORE_TARGET=ORB_SLAM2_compat
  fi
fi
BUILD="$(pwd)/../generated-artifacts/build/$MODE"
mkdir -p "$BUILD"
EIGEN_INCLUDE="${EIGEN3_INCLUDE_DIR:-/usr/include/eigen3}"
if [[ ! -f "$EIGEN_INCLUDE/Eigen/Core" ]]; then
  for candidate in /nix/store/*-eigen-*/include/eigen3; do
    if [[ -f "$candidate/Eigen/Core" ]]; then EIGEN_INCLUDE="$candidate"; break; fi
  done
fi
ORT_ROOT="${ONNXRUNTIME_ROOT:-$(pwd)/../generated-artifacts/dependencies/onnxruntime-linux-x64-1.23.2}"
LOCAL_OPENCV="$(pwd)/../generated-artifacts/dependencies/opencv3/share/OpenCV"
if [[ -z "${OpenCV_DIR:-}" && -f "$LOCAL_OPENCV/OpenCVConfig.cmake" ]]; then
  OpenCV_DIR="$LOCAL_OPENCV"
fi
EIGEN_CMAKE="${EIGEN_INCLUDE%/include/eigen3}/share/eigen3/cmake"
if [[ -z "${Eigen3_DIR:-}" && -f "$EIGEN_CMAKE/Eigen3Config.cmake" ]]; then
  Eigen3_DIR="$EIGEN_CMAKE"
fi
if [[ -z "${Pangolin_DIR:-}" ]]; then
  for config in /nix/store/*-pangolin-*/lib/cmake/Pangolin/PangolinConfig.cmake; do
    if [[ -f "$config" ]]; then Pangolin_DIR="$(dirname "$config")"; break; fi
  done
fi
CMAKE_COMMON=(-DCMAKE_BUILD_TYPE=Release -DCMAKE_CXX_STANDARD=14 -DCMAKE_CXX_EXTENSIONS=OFF -DCMAKE_FIND_PACKAGE_PREFER_CONFIG=ON "-DEIGEN3_INCLUDE_DIR=$EIGEN_INCLUDE" "-DG2O_EIGEN3_INCLUDE=$EIGEN_INCLUDE")
COMPAT_CXX_FLAGS="-include unistd.h"
for module in photo video objdetect; do
  include="$(pwd)/../generated-artifacts/dependencies/opencv-3.4.20/modules/$module/include"
  if [[ -d "$include" ]]; then COMPAT_CXX_FLAGS="$COMPAT_CXX_FLAGS -I$include"; fi
done
if pkg-config --exists glew; then
  COMPAT_CXX_FLAGS="$COMPAT_CXX_FLAGS $(pkg-config --cflags glew)"
fi
CMAKE_COMMON+=("-DCMAKE_CXX_FLAGS=$COMPAT_CXX_FLAGS")
if [[ -n "${Eigen3_DIR:-}" ]]; then CMAKE_COMMON+=("-DEigen3_DIR=$Eigen3_DIR"); fi
if [[ -n "${OpenCV_DIR:-}" ]]; then CMAKE_COMMON+=("-DOpenCV_DIR=$OpenCV_DIR"); fi
if [[ -n "${Pangolin_DIR:-}" ]]; then CMAKE_COMMON+=("-DPangolin_DIR=$Pangolin_DIR"); fi
for dependency in DBoW2 g2o; do
  pristine_lib="$(pwd)/ORB_SLAM2/Thirdparty/$dependency/lib"
  if [[ "$SOURCE" != "$(pwd)/ORB_SLAM2" && -f "$pristine_lib/lib$dependency.so" ]]; then
    if [[ ! -e "$SOURCE/Thirdparty/$dependency/lib" ]]; then
      ln -s "$pristine_lib" "$SOURCE/Thirdparty/$dependency/lib"
    fi
  else
    cmake -S "$SOURCE/Thirdparty/$dependency" -B "$BUILD/$dependency" "${CMAKE_COMMON[@]}"
    cmake --build "$BUILD/$dependency" -j "$JOBS"
  fi
done
if [[ ! -f ORB_SLAM2/Vocabulary/ORBvoc.txt ]]; then
  tar -xzf ORB_SLAM2/Vocabulary/ORBvoc.txt.tar.gz -C ORB_SLAM2/Vocabulary
fi
cmake -S "$SOURCE" -B "$BUILD/$CORE_TARGET" "${CMAKE_COMMON[@]}" "-DONNXRUNTIME_ROOT=$ORT_ROOT"
cmake --build "$BUILD/$CORE_TARGET" --target ORB_SLAM2 -j "$JOBS"
cmake -S cpp -B "$BUILD/harness" "${CMAKE_COMMON[@]}" \
  "-DORB_ROOT=$SOURCE" "-DWEATHER_MOE=$MOE_CMAKE" "-DONNXRUNTIME_ROOT=$ORT_ROOT"
cmake --build "$BUILD/harness" -j "$JOBS"
echo "Native $MODE binary: $BUILD/harness/rgbd_benchmark"
