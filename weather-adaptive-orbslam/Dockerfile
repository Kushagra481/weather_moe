# Compatibility fallback for the original 2017 C++ code. This image is not
# claimed verified merely because the Dockerfile exists.
FROM ubuntu:18.04
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential cmake git curl ca-certificates pkg-config \
    libeigen3-dev libglew-dev libgl1-mesa-dev libegl1-mesa-dev libx11-dev \
    libpng-dev libjpeg-dev libtiff-dev libssl-dev zlib1g-dev libbz2-dev \
    libreadline-dev libsqlite3-dev libffi-dev liblzma-dev uuid-dev \
    && rm -rf /var/lib/apt/lists/*
# GCC 7 and Eigen 3.3 retain compatibility with upstream ORB-SLAM2 allocators.
# Build a supported Python separately; do not replace SLAM with Python VO.
RUN curl -fL https://www.python.org/ftp/python/3.10.16/Python-3.10.16.tgz -o /tmp/python.tgz \
    && tar -xzf /tmp/python.tgz -C /tmp \
    && cd /tmp/Python-3.10.16 && ./configure --with-ensurepip=install \
    && make -j2 && make install \
    && rm -rf /tmp/Python-3.10.16 /tmp/python.tgz
RUN python3 -m pip install cmake==3.27.9
RUN git clone --depth 1 --branch v0.6 https://github.com/stevenlovegrove/Pangolin.git /tmp/Pangolin \
    && cmake -S /tmp/Pangolin -B /tmp/Pangolin/build -DCMAKE_BUILD_TYPE=Release \
       -DBUILD_EXAMPLES=OFF -DBUILD_TESTS=OFF -DBUILD_PANGOLIN_PYTHON=OFF \
    && cmake --build /tmp/Pangolin/build -j2 && cmake --install /tmp/Pangolin/build \
    && ldconfig && rm -rf /tmp/Pangolin
WORKDIR /work/weather-adaptive-orbslam
COPY requirements.txt ./
RUN python3 -m pip install --upgrade pip \
    && python3 -m pip install torch==2.5.1 --index-url https://download.pytorch.org/whl/cpu \
    && python3 -m pip install -r requirements.txt
COPY . .
ENV ONNXRUNTIME_VERSION=1.20.1
ENV ONNXRUNTIME_ROOT=/work/generated-artifacts/dependencies/onnxruntime-linux-x64-1.20.1
ENV OpenCV_DIR=/work/generated-artifacts/dependencies/opencv3/share/OpenCV
ENV PKG_CONFIG_PATH=/work/generated-artifacts/dependencies/opencv3/lib/pkgconfig
ENV LD_LIBRARY_PATH=/usr/local/lib:/work/generated-artifacts/dependencies/opencv3/lib:/work/generated-artifacts/dependencies/onnxruntime-linux-x64-1.20.1/lib
RUN bash scripts/setup_environment.sh && bash scripts/build_opencv3.sh
RUN bash scripts/build_orbslam2.sh baseline && bash scripts/build_orbslam2.sh moe
CMD ["bash"]
