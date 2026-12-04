#include "../../../01-GPU-Architecture/kernel_timer.cuh"

#include <cstdint>
#include <string_view>
#include <vector>

namespace {
constexpr int kThreads = 128;
constexpr float kGuard = -1234.0f;

struct Mode {
    const char* name;
    int stride;
    int offset;
    int elements_per_thread;
    bool vectorized;
};

constexpr Mode kModes[] = {
    {"scalar_aligned", 1, 0, 1, false},
    {"scalar_offset_1", 1, 1, 1, false},
    {"scalar_stride_4", 4, 0, 1, false},
    {"scalar_group_4", 1, 0, 4, false},
    {"vector_float4", 1, 0, 4, true},
};

__global__ void transform_scalar(const float* input, float* output, int count, int stride) {
    const int index = blockIdx.x * blockDim.x + threadIdx.x;
    if (index < count) {
        output[index * stride] = input[index * stride] + 1.0f;
    }
}

template <bool Vectorized>
__global__ void transform_group(const float* input, float* output, int count) {
    const int first = (blockIdx.x * blockDim.x + threadIdx.x) * 4;
    if constexpr (Vectorized) {
        if (first + 3 < count) {
            const float4 value = reinterpret_cast<const float4*>(input)[first / 4];
            reinterpret_cast<float4*>(output)[first / 4] =
                make_float4(value.x + 1.0f, value.y + 1.0f, value.z + 1.0f, value.w + 1.0f);
            return;
        }
    }
#pragma unroll
    for (int lane = 0; lane < 4; ++lane) {
        if (first + lane < count) {
            output[first + lane] = input[first + lane] + 1.0f;
        }
    }
}

bool run_case(Mode mode, int count, bool measure) {
    const auto extent = mode.offset + (count - 1) * mode.stride + 1;
    std::vector<float> input(extent + 4, kGuard);
    std::vector<float> output(input.size(), kGuard), expected(output);
    for (int i = 0; i < count; ++i) {
        const int address = mode.offset + i * mode.stride;
        input[address] = static_cast<float>(i % 61 - 30);
        expected[address] = input[address] + 1.0f;
    }

    float *device_input = nullptr, *device_output = nullptr;
    const size_t bytes = input.size() * sizeof(float);
    CUDA_CHECK(cudaMalloc(&device_input, bytes));
    CUDA_CHECK(cudaMalloc(&device_output, bytes));
    CUDA_CHECK(cudaMemcpy(device_input, input.data(), bytes, cudaMemcpyHostToDevice));
    CUDA_CHECK(cudaMemcpy(device_output, output.data(), bytes, cudaMemcpyHostToDevice));

    const float* in = device_input + mode.offset;
    float* out = device_output + mode.offset;
    if (mode.vectorized &&
        (reinterpret_cast<std::uintptr_t>(in) % alignof(float4) != 0 ||
         reinterpret_cast<std::uintptr_t>(out) % alignof(float4) != 0)) {
        std::fprintf(stderr, "float4 pointers must be naturally aligned\n");
        std::exit(EXIT_FAILURE);
    }
    const int block_work = kThreads * mode.elements_per_thread;
    const int grid = (count + block_work - 1) / block_work;
    const auto launch = [&] {
        if (mode.vectorized) {
            transform_group<true><<<grid, kThreads>>>(in, out, count);
        } else if (mode.elements_per_thread == 4) {
            transform_group<false><<<grid, kThreads>>>(in, out, count);
        } else {
            transform_scalar<<<grid, kThreads>>>(in, out, count, mode.stride);
        }
        CUDA_CHECK(cudaGetLastError());
    };

    launch();
    CUDA_CHECK(cudaDeviceSynchronize());
    CUDA_CHECK(cudaMemcpy(output.data(), device_output, bytes, cudaMemcpyDeviceToHost));
    const bool valid = output == expected;
    if (!valid) {
        std::fprintf(stderr, "%s changed an invalid slot or produced an incorrect value\n", mode.name);
    } else if (measure) {
        const double ms = median_kernel_ms(launch);
        const double logical_gb_s = 2.0 * count * sizeof(float) / (1e6 * ms);
        std::printf("%s,%d,%d,%d,%d,%.8f,%.5f\n",
                    mode.name, count, mode.stride, mode.offset, mode.elements_per_thread, ms, logical_gb_s);
    } else {
        std::printf("PASS: %s N=%d\n", mode.name, count);
    }
    CUDA_CHECK(cudaFree(device_output));
    CUDA_CHECK(cudaFree(device_input));
    return valid;
}
}  // namespace

int main(int argc, char* argv[]) {
    const bool check = argc == 2 && std::string_view(argv[1]) == "--check";
    if (argc != 1 && !check) {
        std::fprintf(stderr, "Usage: alignment_access [--check]\n");
        return EXIT_FAILURE;
    }
    if (!check) {
        std::puts("mode,n,stride,offset,elements_per_thread,device_median_ms,logical_gb_s");
    }
    for (const Mode mode : kModes) {
        if (check) {
            for (const int count : {1, 4, 7, 513}) {
                if (!run_case(mode, count, false)) {
                    return EXIT_FAILURE;
                }
            }
        } else if (!run_case(mode, 1048579, true)) {
            return EXIT_FAILURE;
        }
    }
    return EXIT_SUCCESS;
}
