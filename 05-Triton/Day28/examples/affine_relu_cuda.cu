#include "../../../01-GPU-Architecture/kernel_timer.cuh"

#include <string_view>
#include <vector>

namespace {
constexpr int kThreads = 128;
constexpr float kGuard = -1234.0f;

__global__ void affine_relu(const float* x, float* output, int count) {
    const int index = blockIdx.x * blockDim.x + threadIdx.x;
    if (index < count) {
        output[index] = fmaxf(0.0f, 0.5f * x[index] + 0.25f);
    }
}

bool run(int size, bool measure) {
    std::vector<float> x(size), output(size + kThreads, kGuard), reference(output);
    for (int i = 0; i < size; ++i) {
        x[i] = static_cast<float>(i % 127 - 63) / 16.0f;
        reference[i] = std::max(0.0f, x[i] * 0.5f + 0.25f);
    }

    float *device_input = nullptr, *device_output = nullptr;
    const auto input_bytes = x.size() * sizeof(float);
    const auto output_bytes = output.size() * sizeof(float);
    CUDA_CHECK(cudaMalloc(&device_input, input_bytes));
    CUDA_CHECK(cudaMalloc(&device_output, output_bytes));
    CUDA_CHECK(cudaMemcpy(device_input, x.data(), input_bytes, cudaMemcpyHostToDevice));
    CUDA_CHECK(cudaMemcpy(device_output, output.data(), output_bytes, cudaMemcpyHostToDevice));

    const auto launch = [&] {
        affine_relu<<<(size + kThreads - 1) / kThreads, kThreads>>>(device_input, device_output, size);
        CUDA_CHECK(cudaGetLastError());
    };
    launch();
    CUDA_CHECK(cudaDeviceSynchronize());
    CUDA_CHECK(cudaMemcpy(output.data(), device_output, output_bytes, cudaMemcpyDeviceToHost));
    const bool good = output == reference;
    if (!good) {
        std::fprintf(stderr, "CUDA output or guard mismatch for N=%d\n", size);
    } else if (measure) {
        std::printf("cuda_fused,%d,%d,1,%zu,%.8f\n", size, kThreads, 2 * input_bytes,
                    median_kernel_ms(launch));
    } else {
        std::printf("PASS: N=%d\n", size);
    }
    CUDA_CHECK(cudaFree(device_output));
    CUDA_CHECK(cudaFree(device_input));
    return good;
}
}  // namespace

int main(int argc, char* argv[]) {
    const bool check = argc == 2 && std::string_view(argv[1]) == "--check";
    if (argc != 1 && !check) {
        std::fprintf(stderr, "Usage: affine_relu_cuda [--check]\n");
        return EXIT_FAILURE;
    }
    if (check) {
        for (const int size : {1, 127, 128, 129, 257, 513}) {
            if (!run(size, false)) {
                return EXIT_FAILURE;
            }
        }
    } else {
        std::puts("mode,n,block,launches,modeled_global_bytes,device_median_ms");
        if (!run(4099, true) || !run(1048579, true)) {
            return EXIT_FAILURE;
        }
    }
    return EXIT_SUCCESS;
}
