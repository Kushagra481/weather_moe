#pragma once

#include <array>
#include <memory>
#include <string>
#include <opencv2/core.hpp>

namespace ORB_SLAM2 {

struct WeatherMoEMetrics {
    std::array<int, 2> expert_ids{{-1, -1}};
    std::array<float, 2> weights{{0.f, 0.f}};
    std::array<double, 2> expert_ms{{0., 0.}};
    double encoder_ms = 0.;
    double router_ms = 0.;
    double total_moe_ms = 0.;
    double orb_extraction_ms = 0.;
};

// Persistent in-process ONNX sessions; the public header has no ORT dependency.
class WeatherMoE {
public:
    WeatherMoE(const std::string& modelDirectory, int width, int height,
               float confidenceThreshold, const std::string& provider = "CPUExecutionProvider");
    ~WeatherMoE();
    WeatherMoE(const WeatherMoE&) = delete;
    WeatherMoE& operator=(const WeatherMoE&) = delete;

    cv::Mat Infer(const cv::Mat& grayscale);
    float ConfidenceThreshold() const;
    const std::string& Provider() const;
    static std::string RuntimeVersion();
    static WeatherMoEMetrics LastMetrics();
    static void ResetMetrics();
    static void RecordExtractionMilliseconds(double totalExtractionMilliseconds);

private:
    struct Impl;
    std::unique_ptr<Impl> impl_;
};
}  // namespace ORB_SLAM2
