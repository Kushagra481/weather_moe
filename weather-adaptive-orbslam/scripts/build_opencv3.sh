#!/usr/bin/env bash
# Build the legacy dependency rather than replacing the requested SLAM algorithm.
set -euo pipefail
cd "$(dirname "$0")/.."
DEPENDENCIES="$(pwd)/../generated-artifacts/dependencies"
VERSION=3.4.20
mkdir -p "$DEPENDENCIES"
if [[ ! -d "$DEPENDENCIES/opencv-$VERSION" ]]; then
  curl -fL --retry 2 "https://codeload.github.com/opencv/opencv/tar.gz/$VERSION" \
    -o "$DEPENDENCIES/opencv-$VERSION.tgz"
  tar -xzf "$DEPENDENCIES/opencv-$VERSION.tgz" -C "$DEPENDENCIES"
fi
cmake -S "$DEPENDENCIES/opencv-$VERSION" -B "$DEPENDENCIES/opencv3-build" \
  -DCMAKE_BUILD_TYPE=Release -DCMAKE_CXX_STANDARD=14 \
  "-DCMAKE_INSTALL_PREFIX=$DEPENDENCIES/opencv3" \
  -DBUILD_LIST=core,imgproc,imgcodecs,features2d,calib3d,highgui,videoio,photo,video,objdetect,ml \
  -DBUILD_TESTS=OFF -DBUILD_PERF_TESTS=OFF -DBUILD_EXAMPLES=OFF \
  -DBUILD_opencv_apps=OFF -DBUILD_JAVA=OFF -DBUILD_opencv_python2=OFF \
  -DBUILD_opencv_python3=OFF -DWITH_IPP=OFF -DWITH_ITT=OFF \
  -DWITH_OPENCL=OFF -DWITH_CUDA=OFF -DWITH_FFMPEG=OFF \
  -DWITH_GTK=OFF -DWITH_QT=OFF -DWITH_V4L=OFF \
  -DWITH_OPENEXR=OFF -DWITH_WEBP=OFF -DWITH_JASPER=OFF \
  -DENABLE_PRECOMPILED_HEADERS=OFF
cmake --build "$DEPENDENCIES/opencv3-build" -j "${JOBS:-2}"
cmake --install "$DEPENDENCIES/opencv3-build"
echo "OpenCV_DIR=$DEPENDENCIES/opencv3/share/OpenCV"
