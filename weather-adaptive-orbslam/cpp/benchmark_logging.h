#pragma once

#include <fstream>
#include <iomanip>
#include <stdexcept>
#include <string>
#include "WeatherMoE.h"

struct BenchmarkLog {
    std::ofstream output;
    explicit BenchmarkLog(const std::string& path) : output(path) {
        if (!output) throw std::runtime_error("Cannot open frame log " + path);
        output << "frame,timestamp,tracking_state,pose_valid,keypoints,tracked_map_points,inliers,"
               << "image_io_ms,tracking_ms,encoder_ms,router_ms,expert_0,expert_1,weight_0,weight_1,"
               << "expert_0_ms,expert_1_ms,total_moe_ms,orb_extraction_ms\n";
        output << std::setprecision(17);
    }
    void append(int frame, double timestamp, int state, bool pose_valid, int keypoints,
                int map_points, double io_ms, double tracking_ms,
                const ORB_SLAM2::WeatherMoEMetrics* metrics) {
        output << frame << ',' << timestamp << ',' << state << ',' << pose_valid << ','
               << keypoints << ',' << map_points << ",," << io_ms << ',' << tracking_ms << ',';
        // Inlier flags are not exposed by the untouched System API. Leave unavailable,
        // rather than falsely equating map-point matches with geometric inliers.
        if (metrics) {
            output << metrics->encoder_ms << ',' << metrics->router_ms << ','
                   << metrics->expert_ids[0] << ',' << metrics->expert_ids[1] << ','
                   << metrics->weights[0] << ',' << metrics->weights[1] << ','
                   << metrics->expert_ms[0] << ',' << metrics->expert_ms[1] << ','
                   << metrics->total_moe_ms << ',' << metrics->orb_extraction_ms;
        } else {
            output << ",,,,,,,,,";
        }
        output << '\n';
        output.flush();
    }
};
