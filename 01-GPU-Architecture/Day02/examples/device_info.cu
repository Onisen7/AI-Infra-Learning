
#include "../../cuda_check.cuh"

int main() {
    int count = 0;
    int driver_version = 0;
    int runtime_version = 0;
    CUDA_CHECK(cudaGetDeviceCount(&count));
    if (count == 0) {
        std::fprintf(stderr, "No CUDA device detected\n");
        return EXIT_FAILURE;
    }
    CUDA_CHECK(cudaDriverGetVersion(&driver_version));
    CUDA_CHECK(cudaRuntimeGetVersion(&runtime_version));
    std::printf("driver_api_version=%d runtime_api_version=%d devices=%d\n",
                driver_version, runtime_version, count);

    for (int device = 0; device < count; ++device) {
        cudaDeviceProp properties{};
        CUDA_CHECK(cudaGetDeviceProperties(&properties, device));
        std::printf("device=%d name=%s compute_capability=%d.%d SMs=%d warp_size=%d\n",
                    device, properties.name, properties.major, properties.minor,
                    properties.multiProcessorCount, properties.warpSize);
        std::printf("global_memory_bytes=%zu memory_bus_width_bits=%d l2_cache_bytes=%d\n",
                    properties.totalGlobalMem, properties.memoryBusWidth, properties.l2CacheSize);
        std::printf("max_threads_per_block=%d max_threads_per_SM=%d max_grid_x=%d\n",
                    properties.maxThreadsPerBlock, properties.maxThreadsPerMultiProcessor,
                    properties.maxGridSize[0]);
        std::printf("registers_per_SM=%d shared_memory_per_SM_bytes=%zu\n",
                    properties.regsPerMultiprocessor, properties.sharedMemPerMultiprocessor);
    }
}
