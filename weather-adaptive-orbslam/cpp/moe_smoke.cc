#include "WeatherMoE.h"
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <opencv2/imgcodecs.hpp>
#include <opencv2/imgproc.hpp>
#include <opencv2/core/version.hpp>

int main(int argc, char** argv) {
    try {
        if (argc != 5) {
            std::cerr << "Usage: moe_smoke MODEL_DIR GRAYSCALE_IMAGE OUTPUT_CSV REPETITIONS\n";
            return 2;
        }
        cv::Mat color = cv::imread(argv[2], cv::IMREAD_COLOR);
        if (color.empty()) throw std::runtime_error("Could not read the supplied real image");
        cv::Mat image;
        cv::cvtColor(color, image, cv::COLOR_BGR2GRAY);
        ORB_SLAM2::WeatherMoE moe(argv[1], 320, 240, 0.05f);
        std::ofstream log(argv[3]);
        if (!log) throw std::runtime_error("Could not open inference timing output");
        log << "iteration,encoder_ms,router_ms,expert_0,expert_1,weight_0,weight_1,expert_0_ms,expert_1_ms,total_moe_ms\n";
        const int repetitions = std::stoi(argv[4]);
        if (repetitions < 1) throw std::invalid_argument("Repetitions must be positive");
        for (int index = 0; index < repetitions; ++index) {
            cv::Mat confidence = moe.Infer(image);
            const auto metrics = ORB_SLAM2::WeatherMoE::LastMetrics();
            log << index << ',' << metrics.encoder_ms << ',' << metrics.router_ms << ','
                << metrics.expert_ids[0] << ',' << metrics.expert_ids[1] << ','
                << metrics.weights[0] << ',' << metrics.weights[1] << ','
                << metrics.expert_ms[0] << ',' << metrics.expert_ms[1] << ','
                << metrics.total_moe_ms << '\n';
            if (confidence.size() != image.size() || confidence.type() != CV_32F)
                throw std::runtime_error("Confidence map does not match the original frame");
        }
        std::ofstream metadata(std::string(argv[3]) + ".metadata.json");
        metadata << "{\n  \"purpose\": \"Standalone repeated-image inference, not SLAM\","
                 << "\n  \"iterations\": " << repetitions
                 << ",\n  \"native_opencv\": \"" << CV_VERSION
                 << "\",\n  \"onnxruntime\": \"" << moe.RuntimeVersion()
                 << "\",\n  \"execution_provider\": \"" << moe.Provider()
                 << "\",\n  \"compiler\": \"" << __VERSION__ << "\"\n}\n";
        std::cout << "Real C++ ONNX inference completed; provider=" << moe.Provider()
                  << ". This is an inference smoke test, NOT a SLAM benchmark.\n";
        return 0;
    } catch (const std::exception& error) {
        std::cerr << "Inference failed: " << error.what() << '\n';
        return 1;
    }
}
