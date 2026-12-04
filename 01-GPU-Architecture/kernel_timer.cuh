#pragma once

#include "cuda_check.cuh"

#include <algorithm>
#include <array>
#include <cmath>

// Launch is the measured work in the default stream. It checks each launch.
template <typename Launch>
double median_kernel_ms(Launch launch) {
    constexpr int warmups = 5;
    constexpr int samples = 7;
    constexpr int launches_per_sample = 10;
    for (int repeat = 0; repeat < warmups; ++repeat) {
        launch();
    }
    CUDA_CHECK(cudaDeviceSynchronize());

    cudaEvent_t start{}, stop{};
    CUDA_CHECK(cudaEventCreate(&start));
    CUDA_CHECK(cudaEventCreate(&stop));
    std::array<float, samples> durations{};
    for (float& duration : durations) {
        CUDA_CHECK(cudaEventRecord(start));
        for (int repeat = 0; repeat < launches_per_sample; ++repeat) {
            launch();
        }
        CUDA_CHECK(cudaEventRecord(stop));
        CUDA_CHECK(cudaEventSynchronize(stop));
        float elapsed_ms = 0.0f;
        CUDA_CHECK(cudaEventElapsedTime(&elapsed_ms, start, stop));
        duration = elapsed_ms / launches_per_sample;
    }
    CUDA_CHECK(cudaEventDestroy(stop));
    CUDA_CHECK(cudaEventDestroy(start));

    std::sort(durations.begin(), durations.end());
    const double median = durations[durations.size() / 2];
    if (!std::isfinite(median) || median <= 0.0) {
        std::fprintf(stderr, "Timing unavailable at CUDA event resolution\n");
        std::exit(EXIT_FAILURE);
    }
    return median;
}
