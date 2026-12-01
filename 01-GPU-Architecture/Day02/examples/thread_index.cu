
#include "../../cuda_check.cuh"

#include <vector>

struct ThreadIndex {
    unsigned block, thread, global, warp_in_grid, lane;
};

__global__ void collect_indices(ThreadIndex* output, unsigned count) {
    const unsigned index = blockIdx.x * blockDim.x + threadIdx.x;
    if (index < count) {
        // Warps start at each block boundary, even with a partial warp.
        const unsigned warps_per_block = (blockDim.x + warpSize - 1) / warpSize;
        const unsigned warp_in_block = threadIdx.x / warpSize;
        output[index] = {
            blockIdx.x, threadIdx.x, index,
            blockIdx.x * warps_per_block + warp_in_block, threadIdx.x % warpSize,
        };
    }
}

int main() {
    constexpr unsigned count = 67;
    constexpr unsigned threads = 33;
    constexpr unsigned blocks = (count + threads - 1) / threads;

    int device = 0;
    cudaDeviceProp properties{};
    CUDA_CHECK(cudaGetDevice(&device));
    CUDA_CHECK(cudaGetDeviceProperties(&properties, device));

    ThreadIndex* device_output = nullptr;
    std::vector<ThreadIndex> output(count);
    const size_t bytes = count * sizeof(ThreadIndex);
    CUDA_CHECK(cudaMalloc(&device_output, bytes));
    collect_indices<<<blocks, threads>>>(device_output, count);
    CUDA_CHECK(cudaGetLastError());
    CUDA_CHECK(cudaDeviceSynchronize());
    CUDA_CHECK(cudaMemcpy(output.data(), device_output, bytes, cudaMemcpyDeviceToHost));
    CUDA_CHECK(cudaFree(device_output));

    const unsigned warp_size = properties.warpSize;
    const unsigned warps_per_block = (threads + warp_size - 1) / warp_size;
    std::puts("block,thread,global,logical_warp,lane");
    for (unsigned i = 0; i < count; ++i) {
        const auto& row = output[i];
        const unsigned thread = i % threads;
        if (row.block != i / threads || row.thread != thread || row.global != i ||
            row.warp_in_grid != (i / threads) * warps_per_block + thread / warp_size ||
            row.lane != thread % warp_size) {
            std::fprintf(stderr, "Unexpected indices at %u\n", i);
            return EXIT_FAILURE;
        }
        // Printing host-side by index does not imply a particular GPU execution order.
        std::printf("%u,%u,%u,%u,%u\n", row.block, row.thread, row.global,
                    row.warp_in_grid, row.lane);
    }
    std::puts("Thread indices: PASS");
}
