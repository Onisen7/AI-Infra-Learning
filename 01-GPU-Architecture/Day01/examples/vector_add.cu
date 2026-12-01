
#include "../../cuda_check.cuh"

#include <vector>

__global__ void vector_add(const float* a, const float* b, float* output, int count) {
    const int index = blockIdx.x * blockDim.x + threadIdx.x;
    if (index < count) {
        output[index] = a[index] + b[index];
    }
}

int main() {
    constexpr int count = 1003;  // Deliberately leaves a partial final block.
    constexpr int threads = 128;
    constexpr int blocks = (count + threads - 1) / threads;
    constexpr size_t bytes = count * sizeof(float);
    std::vector<float> a(count), b(count), output(count);
    for (int i = 0; i < count; ++i) {
        a[i] = static_cast<float>(i % 19);
        b[i] = static_cast<float>(i % 7 - 3);
    }

    float* device_a = nullptr;
    float* device_b = nullptr;
    float* device_output = nullptr;
    CUDA_CHECK(cudaMalloc(&device_a, bytes));
    CUDA_CHECK(cudaMalloc(&device_b, bytes));
    CUDA_CHECK(cudaMalloc(&device_output, bytes));
    CUDA_CHECK(cudaMemcpy(device_a, a.data(), bytes, cudaMemcpyHostToDevice));
    CUDA_CHECK(cudaMemcpy(device_b, b.data(), bytes, cudaMemcpyHostToDevice));

    vector_add<<<blocks, threads>>>(device_a, device_b, device_output, count);
    CUDA_CHECK(cudaGetLastError());        // Check launch configuration errors.
    CUDA_CHECK(cudaDeviceSynchronize());  // Wait for execution and surface device errors.
    CUDA_CHECK(cudaMemcpy(output.data(), device_output, bytes, cudaMemcpyDeviceToHost));

    CUDA_CHECK(cudaFree(device_output));
    CUDA_CHECK(cudaFree(device_b));
    CUDA_CHECK(cudaFree(device_a));

    for (int i = 0; i < count; ++i) {
        if (output[i] != a[i] + b[i]) {
            std::fprintf(stderr, "Mismatch at index %d\n", i);
            return EXIT_FAILURE;
        }
    }
    std::printf("CUDA vector add: PASS (%d elements)\n", count);
}
