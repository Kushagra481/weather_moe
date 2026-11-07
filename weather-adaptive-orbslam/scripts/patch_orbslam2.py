#!/usr/bin/env python3
"""Copy upstream and apply explicit, reviewable MoE-only integration changes."""
import argparse
import difflib
import shutil
import subprocess
from pathlib import Path
from scripts.verify_upstream import verify

UPSTREAM_COMMIT = "f2e6f51cdc8d067655d90a78c06261378e07e8f3"


def replace_once(text: str, before: str, after: str, label: str) -> str:
    if text.count(before) != 1:
        raise RuntimeError(f"{label}: expected one exact upstream integration point")
    return text.replace(before, after, 1)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path, default=Path("ORB_SLAM2"))
    parser.add_argument("--destination", type=Path, default=Path("ORB_SLAM2_moe"))
    args = parser.parse_args()
    actual_commit = verify(args.source)["commit"]
    if actual_commit != UPSTREAM_COMMIT:
        raise RuntimeError(f"Expected upstream commit {UPSTREAM_COMMIT}, got {actual_commit}")
    if args.destination.exists():
        raise FileExistsError(
            f"{args.destination} exists. Use a fresh destination; the patcher never deletes an existing build."
        )
    shutil.copytree(
        args.source, args.destination,
        ignore=shutil.ignore_patterns(".git", "build", "lib", "ORBvoc.txt", "*.so", "__pycache__"),
    )
    patches = []

    def write(relative, transform):
        original = (args.source / relative).read_text()
        modified = transform(original)
        (args.destination / relative).write_text(modified)
        patches.extend(difflib.unified_diff(
            original.splitlines(True), modified.splitlines(True),
            fromfile=f"upstream/{relative}", tofile=f"moe/{relative}",
        ))

    def header(text):
        text = replace_once(text, "#include <vector>", '#include <vector>\n#include <memory>\n#include "WeatherMoE.h"', "extractor includes")
        return replace_once(
            text, "    std::vector<cv::Mat> mvImagePyramid;",
            "    void SetWeatherMoE(std::shared_ptr<WeatherMoE> module) { mpWeatherMoE = module; }\n"
            "    std::shared_ptr<WeatherMoE> mpWeatherMoE;\n"
            "    cv::Mat mReliability;\n"
            "    std::vector<cv::Mat> mvImagePyramid;",
            "extractor members",
        )

    def extractor(text):
        text = replace_once(text, '#include "ORBextractor.h"', '#include "ORBextractor.h"\n#include <chrono>', "extractor clock")
        text = replace_once(
            text, "    // Pre-compute the scale pyramid\n    ComputePyramid(image);",
            "    const auto extraction_start = std::chrono::steady_clock::now();\n"
            "    WeatherMoE::ResetMetrics();\n"
            "    mReliability.release();\n"
            "    if (mpWeatherMoE) mReliability = mpWeatherMoE->Infer(image);\n"
            "    // Original scale pyramid, orientation, descriptor and octree code follows.\n"
            "    ComputePyramid(image);",
            "in-process inference",
        )
        text = replace_once(
            text, "                        vToDistributeKeys.push_back(*vit);",
            "                        if (!mReliability.empty()) {\n"
            "                            const int x = std::max(0, std::min(mReliability.cols - 1,\n"
            "                                cvRound(((*vit).pt.x + minBorderX) * mvScaleFactor[level])));\n"
            "                            const int y = std::max(0, std::min(mReliability.rows - 1,\n"
            "                                cvRound(((*vit).pt.y + minBorderY) * mvScaleFactor[level])));\n"
            "                            const float confidence = mReliability.at<float>(y, x);\n"
            "                            if (confidence < mpWeatherMoE->ConfidenceThreshold()) continue;\n"
            "                            (*vit).response *= confidence;\n"
            "                        }\n"
            "                        vToDistributeKeys.push_back(*vit);",
            "candidate confidence before octree selection",
        )
        return replace_once(
            text,
            "        _keypoints.insert(_keypoints.end(), keypoints.begin(), keypoints.end());\n    }\n}",
            "        _keypoints.insert(_keypoints.end(), keypoints.begin(), keypoints.end());\n    }\n"
            "    WeatherMoE::RecordExtractionMilliseconds(std::chrono::duration<double, std::milli>(\n"
            "        std::chrono::steady_clock::now() - extraction_start).count());\n}",
            "extraction latency",
        )

    def tracking(text):
        return replace_once(
            text,
            "    mpORBextractorLeft = new ORBextractor(nFeatures,fScaleFactor,nLevels,fIniThFAST,fMinThFAST);",
            "    mpORBextractorLeft = new ORBextractor(nFeatures,fScaleFactor,nLevels,fIniThFAST,fMinThFAST);\n"
            '    if (!fSettings["WeatherMoE.Enable"].empty() && (int)fSettings["WeatherMoE.Enable"]) {\n'
            "        if (sensor != System::RGBD) throw std::runtime_error(\"WeatherMoE benchmark supports RGB-D only\");\n"
            '        const std::string directory = (std::string)fSettings["WeatherMoE.ModelDirectory"];\n'
            '        const int width = (int)fSettings["WeatherMoE.InputWidth"];\n'
            '        const int height = (int)fSettings["WeatherMoE.InputHeight"];\n'
            '        const float threshold = (float)fSettings["WeatherMoE.ConfidenceThreshold"];\n'
            '        const std::string provider = fSettings["WeatherMoE.ExecutionProvider"].empty()\n'
            '            ? "CPUExecutionProvider" : (std::string)fSettings["WeatherMoE.ExecutionProvider"];\n'
            "        mpORBextractorLeft->SetWeatherMoE(std::make_shared<WeatherMoE>(directory, width, height, threshold, provider));\n"
            "    }",
            "persistent model loading during Tracking initialization",
        )

    def cmake(text):
        return text + """

# WeatherMoE integration; original tracking, mapping, loop closing and BA stay intact.
set(ONNXRUNTIME_ROOT "" CACHE PATH "ONNX Runtime SDK root")
find_library(WEATHER_ORT_LIBRARY onnxruntime HINTS "${ONNXRUNTIME_ROOT}/lib" REQUIRED)
target_sources(ORB_SLAM2 PRIVATE "${PROJECT_SOURCE_DIR}/../cpp/WeatherMoE.cc")
target_include_directories(ORB_SLAM2 PRIVATE
  "${PROJECT_SOURCE_DIR}/../cpp" "${ONNXRUNTIME_ROOT}/include")
set_source_files_properties("${PROJECT_SOURCE_DIR}/../cpp/WeatherMoE.cc"
  PROPERTIES COMPILE_FLAGS "-std=c++17")
target_link_libraries(ORB_SLAM2 "${WEATHER_ORT_LIBRARY}")
set_property(TARGET ORB_SLAM2 APPEND PROPERTY BUILD_RPATH "${ONNXRUNTIME_ROOT}/lib")
"""

    write("include/ORBextractor.h", header)
    write("src/ORBextractor.cc", extractor)
    write("src/Tracking.cc", tracking)
    write("CMakeLists.txt", cmake)
    patch_output = Path("results/integration.patch")
    patch_output.parent.mkdir(parents=True, exist_ok=True)
    patch_output.write_text("".join(patches))
    (args.destination / "UPSTREAM_COMMIT").write_text(actual_commit + "\n")
    print(f"Created {args.destination}; untouched source remains at {args.source}")
    print(f"Reviewable integration diff: {patch_output}")


if __name__ == "__main__":
    main()
