#include "../../../01-GPU-Architecture/kernel_timer.cuh"

#include <cstddef>
#include <string_view>
#include <vector>

namespace {
constexpr unsigned bx = 16;
constexpr unsigned by = 8;
constexpr float guard = -9999.0f;

__global__ void matrix_add(const float* a, const float* b, float* c, unsigned rows, unsigned cols,
                           unsigned lda, unsigned ldb, unsigned ldc) {
    const unsigned col = blockIdx.x * blockDim.x + threadIdx.x;
    const unsigned row = blockIdx.y * blockDim.y + threadIdx.y;
    if (row < rows && col < cols) {
        c[row * ldc + col] = a[row * lda + col] + b[row * ldb + col];
    }
}

bool run_case(unsigned rows, unsigned cols, bool benchmark) {
    const unsigned lda = cols + 3, ldb = cols + 5, ldc = cols + 7;
    std::vector<float> a(rows * lda, guard), b(rows * ldb, guard), c(rows * ldc + 1, guard);
    for (unsigned row = 0; row < rows; ++row) {
        for (unsigned col = 0; col < cols; ++col) {
            a[row * lda + col] = static_cast<float>(static_cast<int>((row + col) % 37) - 20);
            b[row * ldb + col] = static_cast<float>(static_cast<int>((row * 3 + col) % 17) - 8);
        }
    }
    const auto a_bytes = a.size() * sizeof(float);
    const auto b_bytes = b.size() * sizeof(float);
    const auto c_bytes = c.size() * sizeof(float);
    float *da = nullptr, *db = nullptr, *dc = nullptr;
    CUDA_CHECK(cudaMalloc(&da, a_bytes));
    CUDA_CHECK(cudaMalloc(&db, b_bytes));
    CUDA_CHECK(cudaMalloc(&dc, c_bytes));
    CUDA_CHECK(cudaMemcpy(da, a.data(), a_bytes, cudaMemcpyHostToDevice));
    CUDA_CHECK(cudaMemcpy(db, b.data(), b_bytes, cudaMemcpyHostToDevice));
    CUDA_CHECK(cudaMemcpy(dc, c.data(), c_bytes, cudaMemcpyHostToDevice));

    const dim3 block(bx, by);
    const dim3 grid((cols + bx - 1) / bx, (rows + by - 1) / by);
    const auto launch = [&] {
        matrix_add<<<grid, block>>>(da, db, dc, rows, cols, lda, ldb, ldc);
        CUDA_CHECK(cudaGetLastError());
    };
    launch();
    CUDA_CHECK(cudaDeviceSynchronize());
    CUDA_CHECK(cudaMemcpy(c.data(), dc, c_bytes, cudaMemcpyDeviceToHost));

    bool valid = c.back() == guard;
    for (unsigned row = 0; row < rows && valid; ++row) {
        for (unsigned col = 0; col < ldc; ++col) {
            const float expected = col < cols ? a[row * lda + col] + b[row * ldb + col] : guard;
            if (c[row * ldc + col] != expected) {
                std::fprintf(stderr, "Wrong output or padding at (%u,%u) for %ux%u\n", row, col, rows, cols);
                valid = false;
                break;
            }
        }
    }
    if (valid && benchmark) {
        std::printf("%u,%u,%u,%u,%u,%.8f,pass\n", rows, cols, lda, ldb, ldc, median_kernel_ms(launch));
    } else if (valid) {
        std::printf("PASS: %ux%u, grid=(%u,%u), guards\n", rows, cols, grid.x, grid.y);
    }
    CUDA_CHECK(cudaFree(dc));
    CUDA_CHECK(cudaFree(db));
    CUDA_CHECK(cudaFree(da));
    return valid;
}
}

int main(int argc, char** argv) {
    const bool check = argc == 2 && std::string_view(argv[1]) == "--check";
    if (argc != 1 && !check) {
        std::fprintf(stderr, "Usage: %s [--check]\n", argv[0]);
        return EXIT_FAILURE;
    }
    if (check) {
        if (!run_case(1, 1, false) || !run_case(2, 17, false) || !run_case(9, 7, false) ||
            !run_case(8, 16, false) || !run_case(9, 17, false) || !run_case(73, 130, false)) {
            return EXIT_FAILURE;
        }
    } else {
        std::puts("rows,cols,lda,ldb,ldc,median_ms,verification");
        if (!run_case(73, 130, true) || !run_case(257, 513, true)) {
            return EXIT_FAILURE;
        }
    }
    return EXIT_SUCCESS;
}
