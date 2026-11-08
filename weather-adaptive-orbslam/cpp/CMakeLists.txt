cmake_minimum_required(VERSION 3.10)
project(WeatherORB_SLAM2Benchmark LANGUAGES CXX)
set(CMAKE_CXX_STANDARD 11)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(ORB_ROOT "" CACHE PATH "Path to built upstream ORB_SLAM2 or patched ORB_SLAM2_moe")
set(ONNXRUNTIME_ROOT "" CACHE PATH "ONNX Runtime C++ SDK root")
option(WEATHER_MOE "Link the MoE-enabled ORB-SLAM2 build" OFF)
find_package(OpenCV REQUIRED)
find_package(Eigen3 3.1 REQUIRED)
find_package(Pangolin REQUIRED)
find_package(Threads REQUIRED)
if(NOT EXISTS "${ORB_ROOT}/lib/libORB_SLAM2.so")
  message(FATAL_ERROR "Build the actual ORB-SLAM2 library first: ${ORB_ROOT}/lib/libORB_SLAM2.so")
endif()
add_executable(rgbd_benchmark benchmark_main.cc)
target_include_directories(rgbd_benchmark PRIVATE
  "${ORB_ROOT}" "${ORB_ROOT}/include" "${CMAKE_CURRENT_SOURCE_DIR}"
  ${OpenCV_INCLUDE_DIRS} ${EIGEN3_INCLUDE_DIR} ${EIGEN3_INCLUDE_DIRS} ${Pangolin_INCLUDE_DIRS})
target_link_libraries(rgbd_benchmark PRIVATE
  "${ORB_ROOT}/lib/libORB_SLAM2.so" "${ORB_ROOT}/Thirdparty/DBoW2/lib/libDBoW2.so"
  ${OpenCV_LIBS} ${Pangolin_LIBRARIES} Threads::Threads)
set_target_properties(rgbd_benchmark PROPERTIES
  BUILD_RPATH "${ORB_ROOT}/lib;${ORB_ROOT}/Thirdparty/DBoW2/lib;${ORB_ROOT}/Thirdparty/g2o/lib;${ONNXRUNTIME_ROOT}/lib")
if(WEATHER_MOE)
  target_compile_definitions(rgbd_benchmark PRIVATE WEATHER_MOE=1)
  find_library(ONNXRUNTIME_LIBRARY onnxruntime HINTS "${ONNXRUNTIME_ROOT}/lib" REQUIRED)
  target_link_libraries(rgbd_benchmark PRIVATE "${ONNXRUNTIME_LIBRARY}")
endif()
