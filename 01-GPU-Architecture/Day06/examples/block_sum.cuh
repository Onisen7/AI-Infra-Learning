#pragma once

#include <cuda_runtime.h>

// Requires a power-of-two one-dimensional block and one shared slot per
// thread. All threads must call this helper, including padding lanes.
__device__ inline void write_block_sum(float value, float* tile, float* partials) {
    const unsigned thread = threadIdx.x;
    tile[thread] = value;
    __syncthreads();
    for (unsigned stride = blockDim.x / 2; stride != 0; stride /= 2) {
        if (thread < stride) {
            tile[thread] += tile[thread + stride];
        }
        __syncthreads();
    }
    if (thread == 0) {
        partials[blockIdx.x] = tile[0];
    }
}
