
#pragma once

#include <cuda_runtime.h>

#include <cstdio>
#include <cstdlib>

// Keep the original API call and source line in error messages.
inline void check_cuda(cudaError_t status, const char* call, const char* file, int line) {
    if (status != cudaSuccess) {
        std::fprintf(stderr, "%s:%d: %s: %s\n", file, line, call, cudaGetErrorString(status));
        std::exit(EXIT_FAILURE);
    }
}

#define CUDA_CHECK(call) check_cuda((call), #call, __FILE__, __LINE__)
