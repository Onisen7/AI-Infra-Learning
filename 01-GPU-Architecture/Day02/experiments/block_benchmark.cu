
#include "../../cuda_check.cuh"

#include <algorithm>
#include <cmath>
#include <string_view>
#include <vector>

constexpr int warmup = 5;
constexpr int rounds = 15;
constexpr int batch = 20;

__global__ void vector_add(const float* a, const float* b, float* output, unsigned count) {
    const unsigned index = blockIdx.x * blockDim.x + threadIdx.x;
    if (index < count) {
        output[index] = a[index] + b[index];
    }
}

int benchmark_size(unsigned count, const std::vector<int>& block_sizes,
                   const cudaDeviceProp& properties, const cudaFuncAttributes& kernel,
                   int driver_version, int runtime_version) {
    const size_t bytes = count * sizeof(float);
    std::vector<float> a(count), b(count), output(count);
    for (unsigned i = 0; i < count; ++i) {
        a[i] = static_cast<float>(i % 17);
        b[i] = static_cast<float>(static_cast<int>(i % 11) - 5);
    }

    float* device_a = nullptr;
    float* device_b = nullptr;
    float* device_output = nullptr;
    CUDA_CHECK(cudaMalloc(&device_a, bytes));
    CUDA_CHECK(cudaMalloc(&device_b, bytes));
    CUDA_CHECK(cudaMalloc(&device_output, bytes));
    CUDA_CHECK(cudaMemcpy(device_a, a.data(), bytes, cudaMemcpyHostToDevice));
    CUDA_CHECK(cudaMemcpy(device_b, b.data(), bytes, cudaMemcpyHostToDevice));

    cudaEvent_t start, stop;
    CUDA_CHECK(cudaEventCreate(&start));
    CUDA_CHECK(cudaEventCreate(&stop));

    int tested = 0;
    bool verified = true;
    for (const int threads : block_sizes) {
        const unsigned blocks = (count + threads - 1) / threads;
        if (threads > properties.maxThreadsPerBlock || threads > properties.maxThreadsDim[0] ||
            threads > kernel.maxThreadsPerBlock ||
            blocks > static_cast<unsigned>(properties.maxGridSize[0])) {
            std::fprintf(stderr, "Skipped N=%u block=%d: device or kernel launch limit\n",
                         count, threads);
            continue;
        }

        int active_blocks = 0;
        CUDA_CHECK(cudaOccupancyMaxActiveBlocksPerMultiprocessor(
            &active_blocks, vector_add, threads, 0));
        if (active_blocks == 0) {
            std::fprintf(stderr, "Skipped N=%u block=%d: no resident blocks\n", count, threads);
            continue;
        }
        const int warp = properties.warpSize;
        const int warps_per_block = (threads + warp - 1) / warp;
        const int max_warps = properties.maxThreadsPerMultiProcessor / warp;
        const double occupancy = 100.0 * active_blocks * warps_per_block / max_warps;

        // An all-ones FP32 bit pattern is NaN, so a missing store fails verification.
        CUDA_CHECK(cudaMemset(device_output, 0xff, bytes));
        for (int i = 0; i < warmup; ++i) {
            vector_add<<<blocks, threads>>>(device_a, device_b, device_output, count);
            CUDA_CHECK(cudaGetLastError());
        }
        CUDA_CHECK(cudaDeviceSynchronize());

        std::vector<float> samples;
        samples.reserve(rounds);
        for (int i = 0; i < rounds; ++i) {
            CUDA_CHECK(cudaEventRecord(start));
            for (int launch = 0; launch < batch; ++launch) {
                vector_add<<<blocks, threads>>>(device_a, device_b, device_output, count);
                CUDA_CHECK(cudaGetLastError());
            }
            CUDA_CHECK(cudaEventRecord(stop));
            CUDA_CHECK(cudaEventSynchronize(stop));
            float elapsed_ms = 0.0f;
            CUDA_CHECK(cudaEventElapsedTime(&elapsed_ms, start, stop));
            samples.push_back(elapsed_ms / batch);
        }

        CUDA_CHECK(cudaMemcpy(output.data(), device_output, bytes, cudaMemcpyDeviceToHost));
        for (unsigned i = 0; i < count; ++i) {
            if (output[i] != a[i] + b[i]) {
                std::fprintf(stderr, "Mismatch N=%u block=%d index=%u\n", count, threads, i);
                verified = false;
                break;
            }
        }
        if (!verified) {
            break;
        }

        std::sort(samples.begin(), samples.end());
        const double median_ms = samples[samples.size() / 2];  // Fixed odd sample count.
        if (!std::isfinite(median_ms) || median_ms <= 0.0) {
            std::fprintf(stderr, "No resolvable timing for N=%u block=%d\n", count, threads);
            continue;
        }
        const double logical_gb_per_s = 3.0 * bytes / (median_ms * 1e6);
        std::printf("%u,%d,%u,%.8f,%.6f,%d,%.4f,\"%s\",%d.%d,%d,%d,%d.%d.%d,%d,%d,%d,pass\n",
                    count, threads, blocks, median_ms, logical_gb_per_s, active_blocks,
                    occupancy, properties.name, properties.major, properties.minor,
                    driver_version, runtime_version, __CUDACC_VER_MAJOR__, __CUDACC_VER_MINOR__,
                    __CUDACC_VER_BUILD__, warmup, rounds, batch);
        ++tested;
    }

    CUDA_CHECK(cudaEventDestroy(stop));
    CUDA_CHECK(cudaEventDestroy(start));
    CUDA_CHECK(cudaFree(device_output));
    CUDA_CHECK(cudaFree(device_b));
    CUDA_CHECK(cudaFree(device_a));
    if (tested == 0) {
        std::fprintf(stderr, "No successful configurations for N=%u\n", count);
    }
    return verified && tested > 0 ? EXIT_SUCCESS : EXIT_FAILURE;
}

int main(int argc, char** argv) {
    std::vector<unsigned> sizes{1U << 22};
    std::vector<int> block_sizes{16, 32, 64, 128, 256, 512, 1024};
    for (int i = 1; i < argc; ++i) {
        const std::string_view option = argv[i];
        if (option == "--sweep") {
            sizes = {1U << 10, 1U << 16, 1U << 20, 1U << 22, 1U << 24};
        } else if (option == "--warp-boundaries") {
            block_sizes = {31, 32, 33, 63, 64, 65, 127, 128, 129, 255, 256, 257};
        } else {
            std::fprintf(stderr, "Usage: %s [--sweep] [--warp-boundaries]\n", argv[0]);
            return EXIT_FAILURE;
        }
    }

    int device = 0;
    int driver_version = 0;
    int runtime_version = 0;
    cudaDeviceProp properties{};
    cudaFuncAttributes kernel{};
    CUDA_CHECK(cudaGetDevice(&device));
    CUDA_CHECK(cudaGetDeviceProperties(&properties, device));
    CUDA_CHECK(cudaFuncGetAttributes(&kernel, vector_add));
    CUDA_CHECK(cudaDriverGetVersion(&driver_version));
    CUDA_CHECK(cudaRuntimeGetVersion(&runtime_version));

    std::puts("size,block_size,grid_size,median_ms,logical_gb_per_s,active_blocks_per_sm,"
              "theoretical_occupancy_pct,gpu,compute_capability,driver_api_version,"
              "runtime_api_version,nvcc_version,warmup,rounds,batch,verification");
    for (const unsigned size : sizes) {
        if (benchmark_size(size, block_sizes, properties, kernel, driver_version,
                           runtime_version) != EXIT_SUCCESS) {
            return EXIT_FAILURE;
        }
    }
}
