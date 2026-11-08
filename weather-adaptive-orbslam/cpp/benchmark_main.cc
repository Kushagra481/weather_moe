#include <System.h>
#include <MapPoint.h>
#include "Thirdparty/DBoW2/DUtils/Random.h"
#include "benchmark_logging.h"
#include <chrono>
#include <fstream>
#include <iostream>
#include <sstream>
#include <stdexcept>
#include <string>
#include <sys/resource.h>
#include <thread>
#include <vector>
#include <opencv2/imgcodecs.hpp>
#include <opencv2/core/version.hpp>

using Clock = std::chrono::steady_clock;
struct RGBDFrame { double timestamp; std::string rgb, depth; };

int main(int argc, char** argv) {
    try {
        if (argc != 8 && argc != 9) {
            std::cerr << "Usage: rgbd_benchmark VOCAB SETTINGS SEQUENCE ASSOCIATIONS OUTPUT_DIR MAX_FRAMES REALTIME_0_OR_1 [SEED]\n";
            return 2;
        }
        const int seed = argc == 9 ? std::stoi(argv[8]) : 2026;
        DUtils::Random::SeedRandOnce(seed);
        cv::setRNGSeed(seed);
        std::ifstream associations(argv[4]);
        if (!associations) throw std::runtime_error("Cannot open RGB/depth associations");
        std::vector<RGBDFrame> frames;
        std::string line;
        while (std::getline(associations, line)) {
            if (line.empty() || line[0] == '#') continue;
            std::istringstream row(line);
            RGBDFrame frame;
            double depth_time;
            if (!(row >> frame.timestamp >> frame.rgb >> depth_time >> frame.depth))
                throw std::runtime_error("Malformed RGB/depth association line");
            if (!frames.empty() && frame.timestamp <= frames.back().timestamp)
                throw std::runtime_error("RGB timestamps are not strictly increasing");
            frames.push_back(frame);
        }
        int limit = std::stoi(argv[6]);
        if (limit > 0 && static_cast<std::size_t>(limit) < frames.size()) frames.resize(limit);
        if (frames.empty()) throw std::runtime_error("No input RGB-D frames");
        const bool realtime = std::stoi(argv[7]) != 0;
        const std::string sequence(argv[3]), output(argv[5]);
        BenchmarkLog log(output + "/frames.csv");
        const auto init_start = Clock::now();
        // Viewer disabled; tracking, local mapping, loop closing and BA remain enabled.
        ORB_SLAM2::System slam(argv[1], argv[2], ORB_SLAM2::System::RGBD, false);
        const double initialization_s =
            std::chrono::duration<double>(Clock::now() - init_start).count();
        const auto wall_start = Clock::now();
        std::size_t successfully_tracked = 0;
        for (std::size_t index = 0; index < frames.size(); ++index) {
            const auto io_start = Clock::now();
            cv::Mat rgb = cv::imread(sequence + "/" + frames[index].rgb, cv::IMREAD_UNCHANGED);
            cv::Mat depth = cv::imread(sequence + "/" + frames[index].depth, cv::IMREAD_UNCHANGED);
            if (rgb.empty() || depth.empty()) throw std::runtime_error("Cannot decode RGB/depth frame");
            const double io_ms =
                std::chrono::duration<double, std::milli>(Clock::now() - io_start).count();
            const auto tracking_start = Clock::now();
            cv::Mat pose = slam.TrackRGBD(rgb, depth, frames[index].timestamp);
            const double tracking_ms =
                std::chrono::duration<double, std::milli>(Clock::now() - tracking_start).count();
            const int state = slam.GetTrackingState();
            const bool valid = state == 2 && !pose.empty();
            successfully_tracked += valid ? 1 : 0;
            int map_points = 0;
            for (auto* point : slam.GetTrackedMapPoints())
                if (point && !point->isBad()) ++map_points;
            ORB_SLAM2::WeatherMoEMetrics metrics;
            const ORB_SLAM2::WeatherMoEMetrics* metric_ptr = nullptr;
#ifdef WEATHER_MOE
            metrics = ORB_SLAM2::WeatherMoE::LastMetrics();
            metric_ptr = &metrics;
#endif
            log.append(static_cast<int>(index), frames[index].timestamp, state, valid,
                       static_cast<int>(slam.GetTrackedKeyPointsUn().size()),
                       map_points, io_ms, tracking_ms, metric_ptr);
            if (realtime && index + 1 < frames.size()) {
                const double interval_ms =
                    (frames[index + 1].timestamp - frames[index].timestamp) * 1000.;
                const double frame_elapsed_ms =
                    std::chrono::duration<double, std::milli>(Clock::now() - io_start).count();
                if (interval_ms > frame_elapsed_ms)
                    std::this_thread::sleep_for(std::chrono::duration<double, std::milli>(interval_ms - frame_elapsed_ms));
            }
        }
        // Shutdown drains asynchronous mapping/loop-closing and any running global BA.
        slam.Shutdown();
        const double wall_s = std::chrono::duration<double>(Clock::now() - wall_start).count();
        if (successfully_tracked >= 2) {
            slam.SaveTrajectoryTUM(output + "/CameraTrajectory.txt");
            slam.SaveKeyFrameTrajectoryTUM(output + "/KeyFrameTrajectory.txt");
        }
        struct rusage usage{};
        getrusage(RUSAGE_SELF, &usage);
        std::ofstream metadata(output + "/execution.json");
        metadata << "{\n  \"random_seed\": " << seed
                 << ",\n  \"frame_count\": " << frames.size()
                 << ",\n  \"tracked_frames\": " << successfully_tracked
                 << ",\n  \"initialization_seconds\": " << initialization_s
                 << ",\n  \"sequence_wall_seconds_including_shutdown\": " << wall_s
                 << ",\n  \"peak_rss_kib\": " << usage.ru_maxrss
                 << ",\n  \"realtime_replay\": " << (realtime ? "true" : "false")
                 << ",\n  \"compiler\": \"" << __VERSION__
                 << "\",\n  \"native_opencv\": \"" << CV_VERSION << "\"";
#ifdef WEATHER_MOE
        metadata << ",\n  \"onnxruntime\": \"" << ORB_SLAM2::WeatherMoE::RuntimeVersion() << "\"";
#endif
        metadata << "\n}\n";
        std::cout << "Completed real ORB-SLAM2 sequence: tracked " << successfully_tracked
                  << '/' << frames.size() << " frames; sequence wall time " << wall_s << "s\n";
        return successfully_tracked >= 2 ? 0 : 3;
    } catch (const std::exception& error) {
        std::cerr << "Benchmark failed: " << error.what() << '\n';
        return 1;
    }
}
