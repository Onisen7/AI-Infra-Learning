#pragma once

#include <cuda_runtime.h>

template <int RowsPerThread>
__global__ void sgemm_register_rows(const float* a, const float* b, float* c, int m, int n, int k) {
    constexpr int block_x = 16, block_y = 8, tile_k = 8;
    constexpr int output_rows = block_y * RowsPerThread;
    __shared__ float a_tile[output_rows][tile_k];
    __shared__ float b_tile[tile_k][block_x];

    const int tx = threadIdx.x, ty = threadIdx.y;
    const int thread = ty * block_x + tx;
    const int first_row = blockIdx.y * output_rows;
    const int first_col = blockIdx.x * block_x;
    float accumulators[RowsPerThread]{};
    for (int k_base = 0; k_base < k; k_base += tile_k) {
        for (int i = thread; i < output_rows * tile_k; i += block_x * block_y) {
            const int local_row = i / tile_k, local_k = i % tile_k;
            const int row = first_row + local_row, p = k_base + local_k;
            a_tile[local_row][local_k] = row < m && p < k ? a[row * k + p] : 0.0f;
        }
        const int b_k = thread / block_x, b_col = thread % block_x;
        const int p = k_base + b_k, col = first_col + b_col;
        b_tile[b_k][b_col] = p < k && col < n ? b[p * n + col] : 0.0f;
        __syncthreads();

        for (int inner = 0; inner < tile_k; ++inner) {
            const float b_value = b_tile[inner][tx];
#pragma unroll
            for (int r = 0; r < RowsPerThread; ++r) {
                accumulators[r] += a_tile[ty * RowsPerThread + r][inner] * b_value;
            }
        }
        __syncthreads();
    }
    const int col = first_col + tx;
#pragma unroll
    for (int r = 0; r < RowsPerThread; ++r) {
        const int row = first_row + ty * RowsPerThread + r;
        if (row < m && col < n) {
            c[row * n + col] = accumulators[r];
        }
    }
}
