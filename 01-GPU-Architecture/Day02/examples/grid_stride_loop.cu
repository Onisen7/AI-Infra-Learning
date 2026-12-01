
#include "../../cuda_check.cuh"

#include <vector>

__global__ void square_by_index(int* output, unsigned count) {
    const unsigned start = blockIdx.x * blockDim.x + threadIdx.x;
    const unsigned stride = gridDim.x * blockDim.x;
    // Each iteration advances by the number of logical threads in the grid.
    for (unsigned index = start; index < count; index += stride) {
        output[index] = static_cast<int>(index * index);
    }
}

int main() {
    constexpr unsigned count = 1003;
    constexpr unsigned blocks = 2;
    constexpr unsigned threads = 32;
    constexpr size_t bytes = count * sizeof(int);
    std::vector<int> output(count);
    int* device_output = nullptr;
    CUDA_CHECK(cudaMalloc(&device_output, bytes));
    square_by_index<<<blocks, threads>>>(device_output, count);
    CUDA_CHECK(cudaGetLastError());
    CUDA_CHECK(cudaDeviceSynchronize());
    CUDA_CHECK(cudaMemcpy(output.data(), device_output, bytes, cudaMemcpyDeviceToHost));
    CUDA_CHECK(cudaFree(device_output));

    for (unsigned i = 0; i < count; ++i) {
        if (output[i] != static_cast<int>(i * i)) {
            std::fprintf(stderr, "Mismatch at index %u\n", i);
            return EXIT_FAILURE;
        }
    }
    std::printf("Grid-stride loop: PASS (%u threads, %u elements)\n", blocks * threads, count);
}
