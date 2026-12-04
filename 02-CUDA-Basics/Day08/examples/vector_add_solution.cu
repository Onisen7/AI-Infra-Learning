#include <cuda_runtime.h>

#include <cstdio>
#include <cstdlib>

namespace {
constexpr int threads = 128;

__global__ void add_elements(const float* a, const float* b, float* c, int size) {
    const unsigned index = blockIdx.x * blockDim.x + threadIdx.x;
    if (index < static_cast<unsigned>(size)) {
        c[index] = a[index] + b[index];
    }
}

void launch_add(const float* a, const float* b, float* c, int size) {
    if (size <= 0) {
        return;
    }
    const int blocks = size / threads + (size % threads != 0);
    add_elements<<<blocks, threads>>>(a, b, c, size);
}
}

// Input and output are device buffers owned by the caller.
extern "C" void solve(const float* a, const float* b, float* c, int size) {
    if (size <= 0) {
        return;
    }
    launch_add(a, b, c, size);
    const cudaError_t submission = cudaGetLastError();
    const cudaError_t result = submission == cudaSuccess ? cudaDeviceSynchronize() : submission;
    if (result != cudaSuccess) {
        std::fprintf(stderr, "Vector addition failed: %s\n", cudaGetErrorString(result));
        std::abort();
    }
}
