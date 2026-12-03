#include "../../../01-GPU-Architecture/cuda_check.cuh"

#include <algorithm>
#include <array>
#include <chrono>
#include <cstdio>
#include <cstring>
#include <limits>
#include <vector>

namespace {
constexpr int kThreads = 128;
constexpr int kStreamCount = 2;
constexpr int kWarmups = 3;
constexpr int kSamples = 7;

struct Mode {
    const char* name;
    bool pinned;
    bool asynchronous;
};

constexpr Mode kModes[] = {
    {"sync_pageable", false, false},
    {"sync_pinned", true, false},
    {"async_pageable", false, true},
    {"async_pinned", true, true},
};

__global__ void transform(float* data, int count) {
    const int index = blockIdx.x * blockDim.x + threadIdx.x;
    if (index < count) {
        data[index] = 2.0f * data[index] + 1.0f;
    }
}

class Pipeline {
public:
    Pipeline(int length, int chunk, Mode mode)
        : length_(length), chunk_(chunk), mode_(mode),
          slots_(mode.asynchronous ? kStreamCount : 1) {
        if (mode_.pinned) {
            CUDA_CHECK(cudaMallocHost(reinterpret_cast<void**>(&input_), length_ * sizeof(float)));
            CUDA_CHECK(cudaMallocHost(reinterpret_cast<void**>(&output_), length_ * sizeof(float)));
        } else {
            pageable_input_.resize(length_);
            pageable_output_.resize(length_);
            input_ = pageable_input_.data();
            output_ = pageable_output_.data();
        }
        for (int i = 0; i < length_; ++i) {
            input_[i] = static_cast<float>(i % 97 - 43);
        }
        for (int slot = 0; slot < slots_; ++slot) {
            CUDA_CHECK(cudaMalloc(&device_[slot], chunk_ * sizeof(float)));
            if (mode_.asynchronous) {
                CUDA_CHECK(cudaStreamCreateWithFlags(&streams_[slot], cudaStreamNonBlocking));
            }
        }
    }

    Pipeline(const Pipeline&) = delete;
    Pipeline& operator=(const Pipeline&) = delete;

    ~Pipeline() {
        for (int slot = 0; slot < slots_; ++slot) {
            if (mode_.asynchronous) {
                CUDA_CHECK(cudaStreamDestroy(streams_[slot]));
            }
            CUDA_CHECK(cudaFree(device_[slot]));
        }
        if (mode_.pinned) {
            CUDA_CHECK(cudaFreeHost(output_));
            CUDA_CHECK(cudaFreeHost(input_));
        }
    }

    double run() {
        std::fill_n(output_, length_, std::numeric_limits<float>::quiet_NaN());
        const auto start = std::chrono::steady_clock::now();
        for (int offset = 0, batch = 0; offset < length_; offset += chunk_, ++batch) {
            const int count = std::min(chunk_, length_ - offset);
            const int blocks = (count + kThreads - 1) / kThreads;
            const int slot = batch % slots_;
            const auto bytes = count * sizeof(float);
            float* const buffer = device_[slot];
            if (mode_.asynchronous) {
                const cudaStream_t stream = streams_[slot];
                CUDA_CHECK(cudaMemcpyAsync(buffer, input_ + offset, bytes, cudaMemcpyHostToDevice, stream));
                transform<<<blocks, kThreads, 0, stream>>>(buffer, count);
                CUDA_CHECK(cudaGetLastError());
                CUDA_CHECK(cudaMemcpyAsync(output_ + offset, buffer, bytes, cudaMemcpyDeviceToHost, stream));
            } else {
                CUDA_CHECK(cudaMemcpy(buffer, input_ + offset, bytes, cudaMemcpyHostToDevice));
                transform<<<blocks, kThreads>>>(buffer, count);
                CUDA_CHECK(cudaGetLastError());
                CUDA_CHECK(cudaMemcpy(output_ + offset, buffer, bytes, cudaMemcpyDeviceToHost));
            }
        }
        if (mode_.asynchronous) {
            for (int slot = 0; slot < slots_; ++slot) {
                CUDA_CHECK(cudaStreamSynchronize(streams_[slot]));
            }
        }
        const auto stop = std::chrono::steady_clock::now();
        for (int i = 0; i < length_; ++i) {
            if (output_[i] != 2.0f * input_[i] + 1.0f) {
                std::fprintf(stderr, "%s: output mismatch at %d\n", mode_.name, i);
                std::exit(EXIT_FAILURE);
            }
        }
        return std::chrono::duration<double, std::milli>(stop - start).count();
    }

private:
    int length_;
    int chunk_;
    Mode mode_;
    int slots_;
    std::vector<float> pageable_input_;
    std::vector<float> pageable_output_;
    float* input_ = nullptr;
    float* output_ = nullptr;
    std::array<float*, kStreamCount> device_{};
    std::array<cudaStream_t, kStreamCount> streams_{};
};
}  // namespace

int main(int argc, char* argv[]) {
    const bool check_only = argc == 2 && std::strcmp(argv[1], "--check") == 0;
    if (argc != 1 && !check_only) {
        std::fprintf(stderr, "Usage: stream_pipeline [--check]\n");
        return EXIT_FAILURE;
    }
    const int length = check_only ? 513 : 1048579;
    const int chunk = check_only ? 256 : 131072;
    int device = 0;
    cudaDeviceProp properties{};
    CUDA_CHECK(cudaGetDevice(&device));
    CUDA_CHECK(cudaGetDeviceProperties(&properties, device));
    std::fprintf(stderr, "GPU=%s, asyncEngineCount=%d\n", properties.name, properties.asyncEngineCount);
    if (!check_only) {
        std::puts("mode,length,chunk,streams,warmups,samples,median_wall_ms,min_wall_ms,max_wall_ms");
    }
    for (const Mode mode : kModes) {
        Pipeline pipeline(length, chunk, mode);
        if (check_only) {
            pipeline.run();
            std::printf("%s: pass (length=%d, chunk=%d)\n", mode.name, length, chunk);
            continue;
        }
        for (int i = 0; i < kWarmups; ++i) {
            pipeline.run();
        }
        std::array<double, kSamples> samples{};
        for (double& sample : samples) {
            sample = pipeline.run();
        }
        std::sort(samples.begin(), samples.end());
        std::printf("%s,%d,%d,%d,%d,%d,%.6f,%.6f,%.6f\n",
                    mode.name, length, chunk, mode.asynchronous ? kStreamCount : 1,
                    kWarmups, kSamples, samples[kSamples / 2], samples.front(), samples.back());
    }
}
