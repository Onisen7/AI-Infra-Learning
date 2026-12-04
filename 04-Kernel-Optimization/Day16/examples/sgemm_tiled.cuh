#pragma once

#include <cuda_runtime.h>

template <int Tile>
__global__ void sgemm_tiled(const float* a, const float* b, float* c, int m, int n, int k) {
    __shared__ float a_tile[Tile][Tile];
    __shared__ float b_tile[Tile][Tile];

    const int tx = threadIdx.x, ty = threadIdx.y;
    const int col = blockIdx.x * Tile + tx;
    const int row = blockIdx.y * Tile + ty;
    float sum = 0.0f;
    for (int start = 0; start < k; start += Tile) {
        const int a_inner = start + tx, b_inner = start + ty;
        a_tile[ty][tx] = row < m && a_inner < k ? a[row * k + a_inner] : 0.0f;
        b_tile[ty][tx] = b_inner < k && col < n ? b[b_inner * n + col] : 0.0f;
        __syncthreads();

        for (int inner = 0; inner < Tile; ++inner) {
            sum += a_tile[ty][inner] * b_tile[inner][tx];
        }
        // Readers must finish before this block overwrites the input tiles.
        __syncthreads();
    }
    if (row < m && col < n) {
        c[row * n + col] = sum;
    }
}
