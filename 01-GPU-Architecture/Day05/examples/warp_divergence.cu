#include "../../cuda_check.cuh"

#include <algorithm>
#include <array>
#include <charconv>
#include <cmath>
#include <cstdint>
#include <string_view>
#include <vector>

constexpr unsigned warp_size = 32;
constexpr unsigned pair_size = 2 * warp_size;
constexpr unsigned block_size = 128;
constexpr unsigned default_size = 1U << 20;
constexpr unsigned max_size = 1U << 24;
constexpr unsigned default_steps = 32;
constexpr unsigned max_steps = 256;
constexpr unsigned warmups = 5;
constexpr unsigned sample_count = 11;
constexpr unsigned launches_per_sample = 10;

enum class Layout { grouped, interleaved };

struct Record {
    std::uint32_t value;
    std::uint32_t right;
};

__device__ __noinline__ std::uint32_t left_path(std::uint32_t value, unsigned steps) {
    for (unsigned step = 0; step < steps; ++step) {
        value = (value ^ (value >> 7)) * 1664525U + 1013904223U;
    }
    return value;
}

__device__ __noinline__ std::uint32_t right_path(std::uint32_t value, unsigned steps) {
    for (unsigned step = 0; step < steps; ++step) {
        value = (value ^ (value << 9)) * 22695477U + 1U;
    }
    return value;
}

__global__ void branch_kernel(const Record* input, std::uint32_t* output,
                               unsigned size, unsigned steps) {
    const unsigned index = blockIdx.x * blockDim.x + threadIdx.x;
    if (index >= size) {
        return;
    }

    // Both layouts use this same kernel and the same contiguous physical addresses.
    const Record task = input[index];
    if (task.right != 0) {
        output[index] = right_path(task.value, steps);
    } else {
        output[index] = left_path(task.value, steps);
    }
}

unsigned logical_index(unsigned physical, unsigned size, Layout layout) {
    if (layout == Layout::grouped || physical >= size - size % pair_size) {
        return physical;
    }
    const unsigned base = physical - physical % pair_size;
    const unsigned offset = physical - base;
    return base + offset / 2 + (offset % 2) * warp_size;
}

bool parse_positive(std::string_view text, unsigned& value, unsigned maximum) {
    const char* end = text.data() + text.size();
    const auto parsed = std::from_chars(text.data(), end, value);
    return parsed.ec == std::errc{} && parsed.ptr == end && value != 0 && value <= maximum;
}

std::uint32_t cpu_expected(Record task, unsigned steps) {
    std::uint32_t value = task.value;
    const bool right = task.right != 0;
    const std::uint32_t multiplier = right ? 22695477U : 1664525U;
    const std::uint32_t increment = right ? 1U : 1013904223U;
    for (unsigned step = 0; step < steps; ++step) {
        const std::uint32_t shifted = right ? value << 9 : value >> 7;
        value = (value ^ shifted) * multiplier + increment;
    }
    return value;
}

bool run_case(Layout layout, const std::vector<Record>& tasks, const std::vector<std::uint32_t>& expected,
              std::vector<Record>& packed, std::vector<std::uint32_t>& actual, Record* device_input,
              std::uint32_t* device_output, unsigned steps, unsigned blocks, const cudaDeviceProp& device,
              int driver, int runtime, bool check_only) {
    const auto size = static_cast<unsigned>(tasks.size());
    const char* name = layout == Layout::grouped ? "grouped" : "interleaved";
    const std::size_t output_bytes = size * sizeof(std::uint32_t);
    const std::size_t input_bytes = size * sizeof(Record);

    // The sentinel is different from this slot's expected value for every input.
    for (unsigned physical = 0; physical < size; ++physical) {
        const unsigned logical = logical_index(physical, size, layout);
        packed[physical] = tasks[logical];
        actual[physical] = ~expected[logical];
    }
    CUDA_CHECK(cudaMemcpy(device_input, packed.data(), input_bytes, cudaMemcpyHostToDevice));
    CUDA_CHECK(cudaMemcpy(device_output, actual.data(), output_bytes, cudaMemcpyHostToDevice));
    branch_kernel<<<blocks, block_size>>>(device_input, device_output, size, steps);
    CUDA_CHECK(cudaGetLastError());
    CUDA_CHECK(cudaDeviceSynchronize());
    CUDA_CHECK(cudaMemcpy(actual.data(), device_output, output_bytes, cudaMemcpyDeviceToHost));
    for (unsigned physical = 0; physical < size; ++physical) {
        const unsigned logical = logical_index(physical, size, layout);
        if (actual[physical] != expected[logical]) {
            std::fprintf(stderr, "Incorrect %s result at logical index %u\n", name, logical);
            return false;
        }
    }
    if (check_only) {
        std::printf("PASS: %s, N=%u, steps=%u\n", name, size, steps);
        return true;
    }

    for (unsigned i = 0; i < warmups; ++i) {
        branch_kernel<<<blocks, block_size>>>(device_input, device_output, size, steps);
        CUDA_CHECK(cudaGetLastError());
    }
    CUDA_CHECK(cudaDeviceSynchronize());

    cudaEvent_t start{}, stop{};
    CUDA_CHECK(cudaEventCreate(&start));
    CUDA_CHECK(cudaEventCreate(&stop));
    std::array<float, sample_count> samples{};
    for (float& sample : samples) {
        CUDA_CHECK(cudaEventRecord(start));
        for (unsigned i = 0; i < launches_per_sample; ++i) {
            branch_kernel<<<blocks, block_size>>>(device_input, device_output, size, steps);
            CUDA_CHECK(cudaGetLastError());
        }
        CUDA_CHECK(cudaEventRecord(stop));
        CUDA_CHECK(cudaEventSynchronize(stop));
        float elapsed = 0.0f;
        CUDA_CHECK(cudaEventElapsedTime(&elapsed, start, stop));
        sample = elapsed / launches_per_sample;
    }
    CUDA_CHECK(cudaEventDestroy(stop));
    CUDA_CHECK(cudaEventDestroy(start));

    std::sort(samples.begin(), samples.end());
    const double median_ms = samples[sample_count / 2];
    if (!std::isfinite(median_ms) || median_ms <= 0.0) {
        std::fprintf(stderr, "Timing not resolvable: %s\n", name);
        return false;
    }
    const double gelements_per_s = size / (median_ms * 1e6);
    std::printf("%u,%s,%u,%u,%.8f,%.8f,%.8f,%.6f,\"%s\",%d.%d,%d,%d,%u,%u,%u,pass\n",
                size, name, steps, block_size, median_ms, samples.front(), samples.back(),
                gelements_per_s, device.name, device.major, device.minor, driver, runtime,
                warmups, sample_count, launches_per_sample);
    return true;
}

int main(int argc, char** argv) {
    unsigned size = default_size;
    unsigned steps = default_steps;
    const std::string_view mode = argc > 2 ? argv[2] : "both";
    const bool check_only = argc == 5 && std::string_view(argv[4]) == "--check";
    if (argc > 5 || (argc > 1 && !parse_positive(argv[1], size, max_size)) ||
        (mode != "both" && mode != "grouped" && mode != "interleaved") ||
        (argc > 3 && !parse_positive(argv[3], steps, max_steps)) ||
        (argc == 5 && !check_only)) {
        std::fprintf(stderr, "Usage: %s [size: 1..16777216] [both|grouped|interleaved] "
                             "[steps: 1..256] [--check]\n", argv[0]);
        return EXIT_FAILURE;
    }

    int current_device{}, driver{}, runtime{};
    cudaDeviceProp device{};
    cudaFuncAttributes kernel{};
    CUDA_CHECK(cudaGetDevice(&current_device));
    CUDA_CHECK(cudaGetDeviceProperties(&device, current_device));
    CUDA_CHECK(cudaFuncGetAttributes(&kernel, branch_kernel));
    CUDA_CHECK(cudaDriverGetVersion(&driver));
    CUDA_CHECK(cudaRuntimeGetVersion(&runtime));
    const unsigned blocks = (size + block_size - 1) / block_size;
    if (device.warpSize != static_cast<int>(warp_size) ||
        block_size > static_cast<unsigned>(device.maxThreadsDim[0]) ||
        block_size > static_cast<unsigned>(device.maxThreadsPerBlock) ||
        block_size > static_cast<unsigned>(kernel.maxThreadsPerBlock) ||
        blocks > static_cast<unsigned>(device.maxGridSize[0])) {
        std::fprintf(stderr, "Unsupported launch configuration: %s\n", device.name);
        return EXIT_FAILURE;
    }

    std::vector<Record> tasks(size), packed(size);
    std::vector<std::uint32_t> expected(size), actual(size);
    for (unsigned logical = 0; logical < size; ++logical) {
        tasks[logical] = {(logical * 31U + 11U) ^ (logical << 3U),
                          logical % pair_size >= warp_size ? 1U : 0U};
        expected[logical] = cpu_expected(tasks[logical], steps);
    }
    Record* device_input = nullptr;
    std::uint32_t* device_output = nullptr;
    CUDA_CHECK(cudaMalloc(&device_input, size * sizeof(Record)));
    CUDA_CHECK(cudaMalloc(&device_output, size * sizeof(std::uint32_t)));

    if (!check_only) {
        std::puts("size,layout,steps,block_size,median_ms,min_ms,max_ms,logical_gelements_per_s,gpu,"
                  "compute_capability,driver_api_version,runtime_api_version,warmup,rounds,"
                  "launches_per_round,verification");
    }
    bool ok = true;
    if (mode != "interleaved") {
        ok = run_case(Layout::grouped, tasks, expected, packed, actual, device_input, device_output,
                      steps, blocks, device, driver, runtime, check_only);
    }
    if (ok && mode != "grouped") {
        ok = run_case(Layout::interleaved, tasks, expected, packed, actual, device_input, device_output,
                      steps, blocks, device, driver, runtime, check_only);
    }
    CUDA_CHECK(cudaFree(device_output));
    CUDA_CHECK(cudaFree(device_input));
    return ok ? EXIT_SUCCESS : EXIT_FAILURE;
}
