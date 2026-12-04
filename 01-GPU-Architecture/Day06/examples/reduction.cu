#include "../../kernel_timer.cuh"
#include "block_sum.cuh"

#include <numeric>
#include <string_view>
#include <vector>

constexpr unsigned threads = 128;

__global__ void reduce_blocks(const float* input, float* partials, unsigned size) {
    __shared__ float tile[threads];
    const unsigned index = blockIdx.x * blockDim.x + threadIdx.x;
    // A tail thread contributes the addition identity but still synchronizes.
    write_block_sum(index < size ? input[index] : 0.0f, tile, partials);
}

bool run_case(unsigned size, bool benchmark) {
    const unsigned blocks = (size + threads - 1) / threads;
    std::vector<float> input(size), partials(blocks);
    for (unsigned index = 0; index < size; ++index) {
        input[index] = static_cast<float>(static_cast<int>(index % 17) - 8);
    }
    float* device_input = nullptr;
    float* device_partials = nullptr;
    const auto input_bytes = size * sizeof(float);
    const auto partial_bytes = blocks * sizeof(float);
    CUDA_CHECK(cudaMalloc(&device_input, input_bytes));
    CUDA_CHECK(cudaMalloc(&device_partials, partial_bytes));
    CUDA_CHECK(cudaMemcpy(device_input, input.data(), input_bytes, cudaMemcpyHostToDevice));
    CUDA_CHECK(cudaMemset(device_partials, 0xff, partial_bytes));

    const auto launch = [&] {
        reduce_blocks<<<blocks, threads>>>(device_input, device_partials, size);
        CUDA_CHECK(cudaGetLastError());
    };
    launch();
    CUDA_CHECK(cudaDeviceSynchronize());
    CUDA_CHECK(cudaMemcpy(partials.data(), device_partials, partial_bytes, cudaMemcpyDeviceToHost));

    bool valid = true;
    for (unsigned block = 0; block < blocks; ++block) {
        const auto first = input.cbegin() + block * threads;
        const auto last = input.cbegin() + std::min(size, (block + 1) * threads);
        if (partials[block] != std::accumulate(first, last, 0.0)) {
            std::fprintf(stderr, "Wrong partial at N=%u, block=%u\n", size, block);
            valid = false;
            break;
        }
    }
    const double result = std::accumulate(partials.cbegin(), partials.cend(), 0.0);
    valid = valid && result == std::accumulate(input.cbegin(), input.cend(), 0.0);
    if (valid && benchmark) {
        std::printf("%u,%u,%.8f,pass\n", size, blocks, median_kernel_ms(launch));
    } else if (valid) {
        std::printf("PASS: N=%u blocks=%u sum=%.0f\n", size, blocks, result);
    }
    CUDA_CHECK(cudaFree(device_partials));
    CUDA_CHECK(cudaFree(device_input));
    return valid;
}

int main(int argc, char** argv) {
    const bool check = argc == 2 && std::string_view(argv[1]) == "--check";
    if (argc != 1 && !check) {
        std::fprintf(stderr, "Usage: %s [--check]\n", argv[0]);
        return EXIT_FAILURE;
    }
    if (check) {
        for (const unsigned size : {1U, 3U, 127U, 128U, 129U, 1003U}) {
            if (!run_case(size, false)) {
                return EXIT_FAILURE;
            }
        }
    } else {
        std::puts("size,blocks,median_ms,verification");
        if (!run_case(1003, true) || !run_case(1U << 20, true)) {
            return EXIT_FAILURE;
        }
    }
    return EXIT_SUCCESS;
}
