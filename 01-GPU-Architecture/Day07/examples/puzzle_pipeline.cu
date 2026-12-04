#include "../../kernel_timer.cuh"
#include "../../Day06/examples/block_sum.cuh"

#include <string_view>
#include <vector>

constexpr unsigned threads = 128;
constexpr float bias = 10.0f;

__device__ float relu(float value) {
    return value > 0.0f ? value : 0.0f;
}

__global__ void map_bias(const float* a, float* scratch, unsigned size) {
    const unsigned index = blockIdx.x * blockDim.x + threadIdx.x;
    if (index < size) {
        scratch[index] = a[index] + bias;
    }
}

__global__ void zip_add(float* scratch, const float* b, unsigned size) {
    const unsigned index = blockIdx.x * blockDim.x + threadIdx.x;
    if (index < size) {
        scratch[index] += b[index];
    }
}

__global__ void apply_relu(float* scratch, unsigned size) {
    const unsigned index = blockIdx.x * blockDim.x + threadIdx.x;
    if (index < size) {
        scratch[index] = relu(scratch[index]);
    }
}

__global__ void reduce(const float* scratch, float* partials, unsigned size) {
    __shared__ float tile[threads];
    const unsigned index = blockIdx.x * blockDim.x + threadIdx.x;
    write_block_sum(index < size ? scratch[index] : 0.0f, tile, partials);
}

__global__ void fused_reduce(const float* a, const float* b, float* partials, unsigned size) {
    __shared__ float tile[threads];
    const unsigned index = blockIdx.x * blockDim.x + threadIdx.x;
    write_block_sum(index < size ? relu((a[index] + bias) + b[index]) : 0.0f, tile, partials);
}

bool run_case(unsigned size, bool benchmark) {
    const unsigned blocks = (size + threads - 1) / threads;
    const auto bytes = size * sizeof(float);
    const auto partial_bytes = blocks * sizeof(float);
    std::vector<float> a(size), b(size), partials(blocks), expected(blocks);
    for (unsigned i = 0; i < size; ++i) {
        a[i] = static_cast<float>(static_cast<int>(i % 23) - 15);
        b[i] = static_cast<float>(static_cast<int>((i * 3) % 19) - 12);
        expected[i / threads] += std::max((a[i] + bias) + b[i], 0.0f);
    }

    float *device_a = nullptr, *device_b = nullptr, *scratch = nullptr, *device_partials = nullptr;
    CUDA_CHECK(cudaMalloc(&device_a, bytes));
    CUDA_CHECK(cudaMalloc(&device_b, bytes));
    CUDA_CHECK(cudaMalloc(&scratch, bytes));
    CUDA_CHECK(cudaMalloc(&device_partials, partial_bytes));
    CUDA_CHECK(cudaMemcpy(device_a, a.data(), bytes, cudaMemcpyHostToDevice));
    CUDA_CHECK(cudaMemcpy(device_b, b.data(), bytes, cudaMemcpyHostToDevice));

    bool valid = true;
    for (const bool fused : {false, true}) {
        const char* name = fused ? "fused" : "separate";
        const auto launch = [&] {
            if (fused) {
                fused_reduce<<<blocks, threads>>>(device_a, device_b, device_partials, size);
            } else {
                map_bias<<<blocks, threads>>>(device_a, scratch, size);
                CUDA_CHECK(cudaGetLastError());
                zip_add<<<blocks, threads>>>(scratch, device_b, size);
                CUDA_CHECK(cudaGetLastError());
                apply_relu<<<blocks, threads>>>(scratch, size);
                CUDA_CHECK(cudaGetLastError());
                reduce<<<blocks, threads>>>(scratch, device_partials, size);
            }
            CUDA_CHECK(cudaGetLastError());
        };
        CUDA_CHECK(cudaMemset(device_partials, 0xff, partial_bytes));
        launch();
        CUDA_CHECK(cudaDeviceSynchronize());
        CUDA_CHECK(cudaMemcpy(partials.data(), device_partials, partial_bytes, cudaMemcpyDeviceToHost));
        if (partials != expected) {
            std::fprintf(stderr, "Wrong %s partials for N=%u\n", name, size);
            valid = false;
            break;
        }
        if (benchmark) {
            std::printf("%u,%s,%.8f,pass\n", size, name, median_kernel_ms(launch));
        } else {
            std::printf("PASS: %s N=%u blocks=%u\n", name, size, blocks);
        }
    }

    CUDA_CHECK(cudaFree(device_partials));
    CUDA_CHECK(cudaFree(scratch));
    CUDA_CHECK(cudaFree(device_b));
    CUDA_CHECK(cudaFree(device_a));
    return valid;
}

int main(int argc, char** argv) {
    const bool check = argc == 2 && std::string_view(argv[1]) == "--check";
    if (argc != 1 && !check) {
        std::fprintf(stderr, "Usage: %s [--check]\n", argv[0]);
        return EXIT_FAILURE;
    }
    if (check) {
        for (const unsigned size : {1U, 65U, 128U, 129U, 1003U}) {
            if (!run_case(size, false)) {
                return EXIT_FAILURE;
            }
        }
    } else {
        std::puts("size,variant,median_ms,verification");
        if (!run_case(1003, true) || !run_case(1U << 20, true)) {
            return EXIT_FAILURE;
        }
    }
    return EXIT_SUCCESS;
}
