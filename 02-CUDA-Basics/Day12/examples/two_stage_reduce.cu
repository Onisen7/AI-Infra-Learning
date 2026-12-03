#include "../../../01-GPU-Architecture/kernel_timer.cuh"
#include "../../../01-GPU-Architecture/Day06/examples/block_sum.cuh"

#include <numeric>
#include <string_view>
#include <vector>

constexpr unsigned threads = 128;
constexpr unsigned warp_threads = 32;
constexpr unsigned warp_count = threads / warp_threads;

__global__ void stage_one(const float* input, float* partials, unsigned size) {
    __shared__ float tile[threads];
    const unsigned index = blockIdx.x * blockDim.x + threadIdx.x;
    write_block_sum(index < size ? input[index] : 0.0f, tile, partials);
}

__device__ float sum_assigned_partials(const float* partials, unsigned count) {
    float total = 0.0f;
    for (unsigned i = threadIdx.x; i < count; i += blockDim.x) {
        total += partials[i];
    }
    return total;
}

__global__ void finish_shared(const float* partials, float* result, unsigned count) {
    __shared__ float tile[threads];
    write_block_sum(sum_assigned_partials(partials, count), tile, result);
}

__device__ float sum_full_warp(float value) {
    // Every lane in this warp must execute each shuffle.
    for (int offset = 16; offset > 0; offset /= 2) {
        value += __shfl_down_sync(0xffffffffU, value, offset);
    }
    return value;
}

__global__ void finish_shuffle(const float* partials, float* result, unsigned count) {
    __shared__ float warp_totals[warp_count];
    const unsigned lane = threadIdx.x % warp_threads;
    const unsigned warp = threadIdx.x / warp_threads;
    const float total = sum_full_warp(sum_assigned_partials(partials, count));
    if (lane == 0) {
        warp_totals[warp] = total;
    }
    __syncthreads();
    if (warp == 0) {
        // All 32 lanes participate; only the first four hold nonzero inputs.
        const float block_total = sum_full_warp(lane < warp_count ? warp_totals[lane] : 0.0f);
        if (lane == 0) {
            result[0] = block_total;
        }
    }
}

bool run_case(unsigned size, bool benchmark) {
    const unsigned blocks = (size + threads - 1) / threads;
    std::vector<float> input(size);
    for (unsigned i = 0; i < size; ++i) {
        input[i] = static_cast<float>(static_cast<int>(i % 17) - 8);
    }
    const double expected = std::accumulate(input.begin(), input.end(), 0.0);
    float *data = nullptr, *partials = nullptr, *result = nullptr;
    CUDA_CHECK(cudaMalloc(&data, size * sizeof(float)));
    CUDA_CHECK(cudaMalloc(&partials, blocks * sizeof(float)));
    CUDA_CHECK(cudaMalloc(&result, sizeof(float)));
    CUDA_CHECK(cudaMemcpy(data, input.data(), size * sizeof(float), cudaMemcpyHostToDevice));

    bool valid = true;
    for (const bool shuffle : {false, true}) {
        const char* name = shuffle ? "shuffle" : "shared";
        const auto launch = [&] {
            stage_one<<<blocks, threads>>>(data, partials, size);
            CUDA_CHECK(cudaGetLastError());
            if (shuffle) {
                finish_shuffle<<<1, threads>>>(partials, result, blocks);
            } else {
                finish_shared<<<1, threads>>>(partials, result, blocks);
            }
            CUDA_CHECK(cudaGetLastError());
        };
        CUDA_CHECK(cudaMemset(partials, 0xff, blocks * sizeof(float)));
        CUDA_CHECK(cudaMemset(result, 0xff, sizeof(float)));
        launch();
        CUDA_CHECK(cudaDeviceSynchronize());
        float actual = 0.0f;
        CUDA_CHECK(cudaMemcpy(&actual, result, sizeof(float), cudaMemcpyDeviceToHost));
        if (actual != expected) {
            std::fprintf(stderr, "Incorrect %s sum for N=%u: %g instead of %g\n",
                         name, size, actual, expected);
            valid = false;
            break;
        }
        if (benchmark) {
            std::printf("%u,%u,%s,%.8f,pass\n", size, blocks, name, median_kernel_ms(launch));
        } else {
            std::printf("PASS: %s N=%u partials=%u sum=%.0f\n", name, size, blocks, actual);
        }
    }
    CUDA_CHECK(cudaFree(result));
    CUDA_CHECK(cudaFree(partials));
    CUDA_CHECK(cudaFree(data));
    return valid;
}

int main(int argc, char** argv) {
    const bool check = argc == 2 && std::string_view(argv[1]) == "--check";
    if (argc != 1 && !check) {
        std::fprintf(stderr, "Usage: %s [--check]\n", argv[0]);
        return EXIT_FAILURE;
    }
    if (check) {
        for (const unsigned size : {1U, 127U, 128U, 129U, 1003U, 16385U}) {
            if (!run_case(size, false)) {
                return EXIT_FAILURE;
            }
        }
    } else {
        std::puts("size,partials,final_variant,median_ms,verification");
        if (!run_case(1003, true) || !run_case(1U << 20, true)) {
            return EXIT_FAILURE;
        }
    }
    return EXIT_SUCCESS;
}
