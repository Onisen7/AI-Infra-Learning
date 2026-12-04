#include "../../cuda_check.cuh"

#include <algorithm>
#include <array>
#include <charconv>
#include <cmath>
#include <cstddef>
#include <limits>
#include <string_view>
#include <vector>

constexpr unsigned warp_size = 32;
constexpr unsigned block_size = 128;
constexpr unsigned default_size = 1U << 22;
constexpr unsigned max_size = 1U << 26;
constexpr unsigned warmups = 5;
constexpr unsigned rounds = 11;
constexpr unsigned launches = 10;
constexpr std::array<unsigned, 6> strides{1, 2, 4, 8, 16, 32};

__global__ void copy_pattern(const float* input, float* output, unsigned size,
                             unsigned stride, unsigned tile_size, unsigned complete_size) {
    const unsigned index = blockIdx.x * blockDim.x + threadIdx.x;
    if (index >= size) {
        return;
    }

    unsigned source = index;
    if (index < complete_size) {
        // Each complete tile represents 32 rows with 'stride' columns.
        const unsigned tile_base = index - index % tile_size;
        const unsigned offset = index - tile_base;
        const unsigned row = offset % warp_size;
        const unsigned column = offset / warp_size;
        source = tile_base + row * stride + column;
    }
    output[index] = input[source];
}

bool parse_unsigned(std::string_view text, unsigned& value) {
    const auto end = text.data() + text.size();
    const auto result = std::from_chars(text.data(), end, value);
    return result.ec == std::errc{} && result.ptr == end;
}

bool run_case(const std::vector<float>& input, std::vector<float>& output,
              const float* device_input, float* device_output, unsigned stride,
              unsigned blocks, const cudaDeviceProp& device, int driver, int runtime) {
    const auto size = static_cast<unsigned>(input.size());
    const unsigned tile_size = warp_size * stride;
    const unsigned complete_size = size - size % tile_size;
    const std::size_t bytes = size * sizeof(float);

    // Poison output before validation so a missing write cannot pass.
    CUDA_CHECK(cudaMemset(device_output, 0xff, bytes));
    copy_pattern<<<blocks, block_size>>>(device_input, device_output, size, stride,
                                         tile_size, complete_size);
    CUDA_CHECK(cudaGetLastError());
    CUDA_CHECK(cudaDeviceSynchronize());
    CUDA_CHECK(cudaMemcpy(output.data(), device_output, bytes, cudaMemcpyDeviceToHost));

    auto actual = output.cbegin();
    for (unsigned tile = 0; tile < complete_size; tile += tile_size) {
        for (unsigned column = 0; column < stride; ++column) {
            for (unsigned row = 0; row < warp_size; ++row, ++actual) {
                if (*actual != input[tile + row * stride + column]) {
                    std::fprintf(stderr, "Incorrect complete tile for stride %u at output %td\n",
                                 stride, actual - output.cbegin());
                    return false;
                }
            }
        }
    }
    if (!std::equal(actual, output.cend(), input.cbegin() + complete_size)) {
        std::fprintf(stderr, "Incorrect tail for stride %u\n", stride);
        return false;
    }

    cudaEvent_t start{}, stop{};
    CUDA_CHECK(cudaEventCreate(&start));
    CUDA_CHECK(cudaEventCreate(&stop));
    for (unsigned i = 0; i < warmups; ++i) {
        copy_pattern<<<blocks, block_size>>>(device_input, device_output, size, stride,
                                             tile_size, complete_size);
        CUDA_CHECK(cudaGetLastError());
    }
    CUDA_CHECK(cudaDeviceSynchronize());

    std::array<float, rounds> samples{};
    for (float& sample : samples) {
        CUDA_CHECK(cudaEventRecord(start));
        for (unsigned i = 0; i < launches; ++i) {
            copy_pattern<<<blocks, block_size>>>(device_input, device_output, size, stride,
                                                 tile_size, complete_size);
            CUDA_CHECK(cudaGetLastError());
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
        std::fprintf(stderr, "Timing not resolvable for stride %u\n", stride);
        return false;
    }
    const double logical_gb_per_s = 2.0 * bytes / (median_ms * 1e6);
    std::printf("%u,%u,%u,%u,%.8f,%.6f,\"%s\",%d.%d,%d,%d,%u,%u,%u,pass\n",
                size, stride, block_size, blocks, median_ms, logical_gb_per_s,
                device.name, device.major, device.minor, driver, runtime, warmups, rounds, launches);
    return true;
}

int main(int argc, char** argv) {
    unsigned size = default_size;
    unsigned only_stride = 0;
    if (argc > 3 ||
        (argc > 1 && (!parse_unsigned(argv[1], size) || size == 0 || size > max_size)) ||
        (argc > 2 && (!parse_unsigned(argv[2], only_stride) ||
                      std::find(strides.begin(), strides.end(), only_stride) == strides.end()))) {
        std::fprintf(stderr, "Usage: %s [size: 1..67108864] [stride: 1,2,4,8,16,32]\n", argv[0]);
        return EXIT_FAILURE;
    }

    int current_device{}, driver{}, runtime{};
    cudaDeviceProp device{};
    cudaFuncAttributes kernel{};
    CUDA_CHECK(cudaGetDevice(&current_device));
    CUDA_CHECK(cudaGetDeviceProperties(&device, current_device));
    CUDA_CHECK(cudaFuncGetAttributes(&kernel, copy_pattern));
    CUDA_CHECK(cudaDriverGetVersion(&driver));
    CUDA_CHECK(cudaRuntimeGetVersion(&runtime));
    const unsigned blocks = (size + block_size - 1) / block_size;
    if (device.major < 6 || device.warpSize != static_cast<int>(warp_size) ||
        block_size > static_cast<unsigned>(device.maxThreadsPerBlock) ||
        block_size > static_cast<unsigned>(device.maxThreadsDim[0]) ||
        block_size > static_cast<unsigned>(kernel.maxThreadsPerBlock) ||
        blocks > static_cast<unsigned>(device.maxGridSize[0])) {
        std::fprintf(stderr, "Unsupported device or launch configuration: %s\n", device.name);
        return EXIT_FAILURE;
    }

    std::vector<float> input(size), output(size);
    for (unsigned i = 0; i < size; ++i) {
        // Distinct within every supported tile and exactly representable in FP32.
        input[i] = static_cast<float>(i % 65521);
    }
    const std::size_t bytes = size * sizeof(float);
    float* device_input = nullptr;
    float* device_output = nullptr;
    CUDA_CHECK(cudaMalloc(&device_input, bytes));
    CUDA_CHECK(cudaMalloc(&device_output, bytes));
    CUDA_CHECK(cudaMemcpy(device_input, input.data(), bytes, cudaMemcpyHostToDevice));

    std::puts("size,stride,block_size,grid_size,median_ms,logical_gb_per_s,gpu,compute_capability,"
              "driver_api_version,runtime_api_version,warmup,rounds,launches_per_round,verification");
    bool ok = true;
    for (const unsigned stride : strides) {
        if (only_stride == 0 || only_stride == stride) {
            ok = run_case(input, output, device_input, device_output, stride, blocks, device, driver, runtime);
            if (!ok) {
                break;
            }
        }
    }
    CUDA_CHECK(cudaFree(device_output));
    CUDA_CHECK(cudaFree(device_input));
    return ok ? EXIT_SUCCESS : EXIT_FAILURE;
}
