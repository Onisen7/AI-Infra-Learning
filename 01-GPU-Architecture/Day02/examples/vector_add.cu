
#include "../../cuda_check.cuh"

#include <array>

__global__ void vector_add(const int* a, const int* b, int* output, unsigned count) {
    const unsigned index = blockIdx.x * blockDim.x + threadIdx.x;
    // In the last block, only threads with a valid element write to output.
    if (index < count) {
        output[index] = a[index] + b[index];
    }
}

int main() {
    constexpr unsigned count = 65;
    constexpr unsigned threads = 32;
    constexpr unsigned blocks = (count + threads - 1) / threads;
    constexpr size_t bytes = count * sizeof(int);
    std::array<int, count> a{}, b{}, output{};
    for (unsigned i = 0; i < count; ++i) {
        a[i] = static_cast<int>(i);
        b[i] = -static_cast<int>(i / 2);
    }

    int* device_a = nullptr;
    int* device_b = nullptr;
    int* device_output = nullptr;
    CUDA_CHECK(cudaMalloc(&device_a, bytes));
    CUDA_CHECK(cudaMalloc(&device_b, bytes));
    CUDA_CHECK(cudaMalloc(&device_output, bytes));
    CUDA_CHECK(cudaMemcpy(device_a, a.data(), bytes, cudaMemcpyHostToDevice));
    CUDA_CHECK(cudaMemcpy(device_b, b.data(), bytes, cudaMemcpyHostToDevice));
    vector_add<<<blocks, threads>>>(device_a, device_b, device_output, count);
    CUDA_CHECK(cudaGetLastError());
    CUDA_CHECK(cudaDeviceSynchronize());
    CUDA_CHECK(cudaMemcpy(output.data(), device_output, bytes, cudaMemcpyDeviceToHost));
    CUDA_CHECK(cudaFree(device_output));
    CUDA_CHECK(cudaFree(device_b));
    CUDA_CHECK(cudaFree(device_a));

    for (unsigned i = 0; i < count; ++i) {
        if (output[i] != a[i] + b[i]) {
            std::fprintf(stderr, "Mismatch at index %u\n", i);
            return EXIT_FAILURE;
        }
    }
    std::printf("CUDA vector add: PASS (%u blocks x %u threads, %u elements)\n",
                blocks, threads, count);
}
