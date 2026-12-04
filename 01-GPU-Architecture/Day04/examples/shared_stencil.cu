#include "../../cuda_check.cuh"

#include <algorithm>
#include <array>
#include <charconv>
#include <cmath>
#include <cstddef>
#include <string_view>
#include <vector>

constexpr unsigned block_size = 128;
constexpr unsigned default_size = 1U << 22;
constexpr unsigned max_size = 1U << 26;
constexpr unsigned warmups = 5;
constexpr unsigned rounds = 11;
constexpr unsigned launches = 10;
constexpr std::size_t tile_bytes = (block_size + 2) * sizeof(float);

enum class Variant { naive, tiled };

__global__ void stencil_naive(const float* input, float* output, unsigned size) {
    const unsigned i = blockIdx.x * blockDim.x + threadIdx.x;
    if (i >= size) {
        return;
    }
    const float left = i > 0 ? input[i - 1] : 0.0f;
    const float right = i + 1 < size ? input[i + 1] : 0.0f;
    output[i] = (left + input[i]) + right;
}

__global__ void stencil_tiled(const float* input, float* output, unsigned size) {
    extern __shared__ float tile[];
    const unsigned thread = threadIdx.x;
    const unsigned i = blockIdx.x * blockDim.x + thread;
    const unsigned center = thread + 1;

    // Every thread defines its slot, including threads beyond the array tail.
    tile[center] = i < size ? input[i] : 0.0f;
    if (thread == 0) {
        tile[0] = i > 0 ? input[i - 1] : 0.0f;
    }
    if (thread == blockDim.x - 1) {
        tile[blockDim.x + 1] = i + 1 < size ? input[i + 1] : 0.0f;
    }

    // All block threads participate before any of their neighbors read.
    __syncthreads();
    if (i < size) {
        output[i] = (tile[center - 1] + tile[center]) + tile[center + 1];
    }
}

void launch(Variant variant, unsigned blocks, const float* input, float* output, unsigned size) {
    if (variant == Variant::naive) {
        stencil_naive<<<blocks, block_size>>>(input, output, size);
    } else {
        stencil_tiled<<<blocks, block_size, tile_bytes>>>(input, output, size);
    }
    CUDA_CHECK(cudaGetLastError());
}

bool parse_size(std::string_view text, unsigned& size) {
    const char* end = text.data() + text.size();
    const auto result = std::from_chars(text.data(), end, size);
    return result.ec == std::errc{} && result.ptr == end && size > 0 && size <= max_size;
}

bool run_case(Variant variant, unsigned blocks, const std::vector<float>& input,
              std::vector<float>& output, const float* device_input, float* device_output,
              const cudaDeviceProp& device, int driver, int runtime, bool check_only) {
    const char* name = variant == Variant::naive ? "naive" : "tiled";
    const auto size = static_cast<unsigned>(input.size());
    const std::size_t bytes = size * sizeof(float);

    // FP32 bit pattern 0xffffffff is NaN, so a missing store fails comparison.
    CUDA_CHECK(cudaMemset(device_output, 0xff, bytes));
    launch(variant, blocks, device_input, device_output, size);
    CUDA_CHECK(cudaDeviceSynchronize());
    CUDA_CHECK(cudaMemcpy(output.data(), device_output, bytes, cudaMemcpyDeviceToHost));
    for (unsigned i = 0; i < size; ++i) {
        const float left = i == 0 ? 0.0f : input[i - 1];
        const float right = i == size - 1 ? 0.0f : input[i + 1];
        const float expected = (left + input[i]) + right;
        if (output[i] != expected) {
            std::fprintf(stderr, "Incorrect %s result at %u: got %g, expected %g\n",
                         name, i, output[i], expected);
            return false;
        }
    }
    if (check_only) {
        std::printf("PASS: %s, N=%u, block=%u\n", name, size, block_size);
        return true;
    }

    for (unsigned i = 0; i < warmups; ++i) {
        launch(variant, blocks, device_input, device_output, size);
    }
    CUDA_CHECK(cudaDeviceSynchronize());

    cudaEvent_t start{}, stop{};
    CUDA_CHECK(cudaEventCreate(&start));
    CUDA_CHECK(cudaEventCreate(&stop));
    std::array<float, rounds> samples{};
    for (float& sample : samples) {
        CUDA_CHECK(cudaEventRecord(start));
        for (unsigned i = 0; i < launches; ++i) {
            launch(variant, blocks, device_input, device_output, size);
        }
        CUDA_CHECK(cudaEventRecord(stop));
        CUDA_CHECK(cudaEventSynchronize(stop));
        float elapsed = 0.0f;
        CUDA_CHECK(cudaEventElapsedTime(&elapsed, start, stop));
        sample = elapsed / launches;
    }
    CUDA_CHECK(cudaEventDestroy(stop));
    CUDA_CHECK(cudaEventDestroy(start));

    std::sort(samples.begin(), samples.end());
    const double median_ms = samples[rounds / 2];
    if (!std::isfinite(median_ms) || median_ms <= 0.0) {
        std::fprintf(stderr, "Timing not resolvable: %s\n", name);
        return false;
    }
    const double logical_gb_per_s = 2.0 * bytes / (median_ms * 1e6);
    const std::size_t shared_bytes = variant == Variant::naive ? 0 : tile_bytes;
    std::printf("%u,%s,%u,%zu,%.8f,%.6f,\"%s\",%d.%d,%d,%d,%u,%u,%u,pass\n",
                size, name, block_size, shared_bytes, median_ms, logical_gb_per_s, device.name,
                device.major, device.minor, driver, runtime, warmups, rounds, launches);
    return true;
}

int main(int argc, char** argv) {
    unsigned size = default_size;
    const std::string_view mode = argc > 2 ? argv[2] : "both";
    const bool check_only = argc == 4 && std::string_view(argv[3]) == "--check";
    if (argc > 4 || (argc > 1 && !parse_size(argv[1], size)) ||
        (mode != "both" && mode != "naive" && mode != "tiled") ||
        (argc == 4 && !check_only)) {
        std::fprintf(stderr, "Usage: %s [size: 1..67108864] [both|naive|tiled] [--check]\n", argv[0]);
        return EXIT_FAILURE;
    }

    int current_device{}, driver{}, runtime{};
    cudaDeviceProp device{};
    cudaFuncAttributes naive{}, tiled{};
    CUDA_CHECK(cudaGetDevice(&current_device));
    CUDA_CHECK(cudaGetDeviceProperties(&device, current_device));
    CUDA_CHECK(cudaFuncGetAttributes(&naive, stencil_naive));
    CUDA_CHECK(cudaFuncGetAttributes(&tiled, stencil_tiled));
    CUDA_CHECK(cudaDriverGetVersion(&driver));
    CUDA_CHECK(cudaRuntimeGetVersion(&runtime));
    const unsigned blocks = (size + block_size - 1) / block_size;
    if (block_size > static_cast<unsigned>(device.maxThreadsDim[0]) ||
        block_size > static_cast<unsigned>(device.maxThreadsPerBlock) ||
        blocks > static_cast<unsigned>(device.maxGridSize[0]) ||
        (mode != "tiled" && block_size > static_cast<unsigned>(naive.maxThreadsPerBlock)) ||
        (mode != "naive" && (block_size > static_cast<unsigned>(tiled.maxThreadsPerBlock) ||
                             tile_bytes > static_cast<std::size_t>(tiled.maxDynamicSharedSizeBytes)))) {
        std::fprintf(stderr, "Unsupported launch configuration: %s\n", device.name);
        return EXIT_FAILURE;
    }

    std::vector<float> input(size), output(size);
    for (unsigned i = 0; i < size; ++i) {
        // Keep every value and three-term sum exactly representable in FP32.
        input[i] = static_cast<float>(static_cast<int>((i * 37U) % 1009U) - 504);
    }
    const std::size_t bytes = size * sizeof(float);
    float* device_input = nullptr;
    float* device_output = nullptr;
    CUDA_CHECK(cudaMalloc(&device_input, bytes));
    CUDA_CHECK(cudaMalloc(&device_output, bytes));
    CUDA_CHECK(cudaMemcpy(device_input, input.data(), bytes, cudaMemcpyHostToDevice));

    if (!check_only) {
        std::puts("size,variant,block_size,dynamic_shared_bytes,median_ms,logical_gb_per_s,gpu,"
                  "compute_capability,driver_api_version,runtime_api_version,warmup,rounds,"
                  "launches_per_round,verification");
    }
    bool ok = true;
    if (mode != "tiled") {
        ok = run_case(Variant::naive, blocks, input, output, device_input, device_output,
                      device, driver, runtime, check_only);
    }
    if (ok && mode != "naive") {
        ok = run_case(Variant::tiled, blocks, input, output, device_input, device_output,
                      device, driver, runtime, check_only);
    }
    CUDA_CHECK(cudaFree(device_output));
    CUDA_CHECK(cudaFree(device_input));
    return ok ? EXIT_SUCCESS : EXIT_FAILURE;
}
