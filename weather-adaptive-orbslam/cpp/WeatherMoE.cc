#include "WeatherMoE.h"

#include <algorithm>
#include <chrono>
#include <cmath>
#include <numeric>
#include <stdexcept>
#include <vector>
#include <onnxruntime_cxx_api.h>
#include <opencv2/imgproc.hpp>

namespace ORB_SLAM2 {
namespace {
using Clock = std::chrono::steady_clock;
thread_local WeatherMoEMetrics last_metrics;
double milliseconds(Clock::time_point start) {
    return std::chrono::duration<double, std::milli>(Clock::now() - start).count();
}

std::unique_ptr<Ort::Session> loadSession(
    Ort::Env& env, const Ort::SessionOptions& options, const std::string& path) {
    return std::unique_ptr<Ort::Session>(new Ort::Session(env, path.c_str(), options));
}
}  // namespace

struct WeatherMoE::Impl {
    Ort::Env env{ORT_LOGGING_LEVEL_WARNING, "weather-moe"};
    Ort::SessionOptions options;
    Ort::MemoryInfo memory{Ort::MemoryInfo::CreateCpu(OrtArenaAllocator, OrtMemTypeDefault)};
    std::unique_ptr<Ort::Session> encoder;
    std::unique_ptr<Ort::Session> router;
    std::array<std::unique_ptr<Ort::Session>, 5> experts;
    int width;
    int height;
    float threshold;
    std::string provider;

    Impl(const std::string& directory, int w, int h, float t, const std::string& requested)
        : width(w), height(h), threshold(t), provider(requested) {
        if (w <= 0 || h <= 0 || w % 8 || h % 8)
            throw std::invalid_argument("MoE input width/height must be positive multiples of eight");
        if (t < 0.f || t > 1.f)
            throw std::invalid_argument("MoE confidence threshold must be in [0,1]");
        options.SetIntraOpNumThreads(1);
        options.SetInterOpNumThreads(1);
        options.SetGraphOptimizationLevel(GraphOptimizationLevel::ORT_ENABLE_ALL);
        if (requested == "CUDAExecutionProvider") {
            const auto available = Ort::GetAvailableProviders();
            if (std::find(available.begin(), available.end(), requested) == available.end())
                throw std::runtime_error("CUDAExecutionProvider requested but this ORT build does not provide it");
            OrtCUDAProviderOptions cuda_options{};
            options.AppendExecutionProvider_CUDA(cuda_options);
            options.AddConfigEntry("session.disable_cpu_ep_fallback", "1");
        } else if (requested != "CPUExecutionProvider") {
            throw std::invalid_argument("Unsupported execution provider: " + requested);
        }
        // Load all sessions once. Only two expert sessions are invoked per frame.
        encoder = loadSession(env, options, directory + "/encoder.onnx");
        router = loadSession(env, options, directory + "/router.onnx");
        for (std::size_t i = 0; i < experts.size(); ++i)
            experts[i] = loadSession(env, options, directory + "/expert_" + std::to_string(i) + ".onnx");
    }
};

WeatherMoE::WeatherMoE(const std::string& modelDirectory, int width, int height,
                     float confidenceThreshold, const std::string& provider)
    : impl_(new Impl(modelDirectory, width, height, confidenceThreshold, provider)) {}
WeatherMoE::~WeatherMoE() = default;

cv::Mat WeatherMoE::Infer(const cv::Mat& grayscale) {
    if (grayscale.empty() || grayscale.type() != CV_8UC1)
        throw std::invalid_argument("WeatherMoE::Infer requires the actual CV_8UC1 tracking image");
    last_metrics = WeatherMoEMetrics{};
    const auto total_start = Clock::now();
    cv::Mat resized;
    cv::resize(grayscale, resized, cv::Size(impl_->width, impl_->height), 0, 0, cv::INTER_AREA);
    resized.convertTo(resized, CV_32F, 1.0 / 255.0);
    if (!resized.isContinuous()) resized = resized.clone();
    std::array<int64_t, 4> input_shape{{1, 1, impl_->height, impl_->width}};
    auto input = Ort::Value::CreateTensor<float>(
        impl_->memory, resized.ptr<float>(), resized.total(),
        input_shape.data(), input_shape.size());
    const char* image_name[] = {"image"};
    const char* feature_name[] = {"features"};
    const char* probability_name[] = {"probabilities"};
    const char* reliability_name[] = {"reliability_logits"};

    auto start = Clock::now();
    auto encoded = impl_->encoder->Run(Ort::RunOptions{nullptr}, image_name, &input, 1, feature_name, 1);
    last_metrics.encoder_ms = milliseconds(start);
    if (!encoded[0].IsTensor()) throw std::runtime_error("Encoder returned a non-tensor output");
    const auto feature_info = encoded[0].GetTensorTypeAndShapeInfo();
    const auto feature_shape = feature_info.GetShape();
    if (feature_shape.size() != 4 || feature_shape[0] != 1)
        throw std::runtime_error("Unexpected encoder feature shape");

    start = Clock::now();
    auto routed = impl_->router->Run(Ort::RunOptions{nullptr}, feature_name, &encoded[0], 1, probability_name, 1);
    last_metrics.router_ms = milliseconds(start);
    if (routed[0].GetTensorTypeAndShapeInfo().GetElementCount() != 5)
        throw std::runtime_error("Router must output five learned probabilities");
    const float* probabilities = routed[0].GetTensorData<float>();
    std::array<int, 5> ids{{0, 1, 2, 3, 4}};
    std::partial_sort(ids.begin(), ids.begin() + 2, ids.end(),
        [&](int left, int right) { return probabilities[left] > probabilities[right]; });
    const float sum = probabilities[ids[0]] + probabilities[ids[1]];
    if (!std::isfinite(sum) || sum <= 0.f)
        throw std::runtime_error("Router returned invalid Top-2 probabilities");

    cv::Mat fused;
    for (int rank = 0; rank < 2; ++rank) {
        const int expert_id = ids[rank];
        last_metrics.expert_ids[rank] = expert_id;
        last_metrics.weights[rank] = probabilities[expert_id] / sum;
        start = Clock::now();
        // This is the only invocation of expert networks: exactly two sessions.
        auto predicted = impl_->experts[expert_id]->Run(
            Ort::RunOptions{nullptr}, feature_name, &encoded[0], 1, reliability_name, 1);
        last_metrics.expert_ms[rank] = milliseconds(start);
        const auto shape = predicted[0].GetTensorTypeAndShapeInfo().GetShape();
        if (shape.size() != 4 || shape[0] != 1 || shape[1] != 1)
            throw std::runtime_error("Expert output must have shape [1,1,H,W]");
        const int map_height = static_cast<int>(shape[2]);
        const int map_width = static_cast<int>(shape[3]);
        if (fused.empty()) fused = cv::Mat::zeros(map_height, map_width, CV_32F);
        if (fused.rows != map_height || fused.cols != map_width)
            throw std::runtime_error("Expert outputs have inconsistent map dimensions");
        const float* values = predicted[0].GetTensorData<float>();
        float* target = fused.ptr<float>();
        for (std::size_t index = 0; index < fused.total(); ++index)
            target[index] += last_metrics.weights[rank] / (1.f + std::exp(-values[index]));
    }
    cv::Mat full_size;
    cv::resize(fused, full_size, grayscale.size(), 0, 0, cv::INTER_LINEAR);
    last_metrics.total_moe_ms = milliseconds(total_start);
    return full_size;
}

float WeatherMoE::ConfidenceThreshold() const { return impl_->threshold; }
const std::string& WeatherMoE::Provider() const { return impl_->provider; }
std::string WeatherMoE::RuntimeVersion() { return OrtGetApiBase()->GetVersionString(); }
WeatherMoEMetrics WeatherMoE::LastMetrics() { return last_metrics; }
void WeatherMoE::ResetMetrics() { last_metrics = WeatherMoEMetrics{}; }
void WeatherMoE::RecordExtractionMilliseconds(double total) {
    last_metrics.orb_extraction_ms = std::max(0., total - last_metrics.total_moe_ms);
}
}  // namespace ORB_SLAM2
