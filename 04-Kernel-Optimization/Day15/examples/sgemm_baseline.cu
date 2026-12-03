#include "sgemm_benchmark.cuh"
#include "sgemm_naive.cuh"

#include <string_view>

#ifdef WITH_CUBLAS
#include <cublas_v2.h>

void check_blas(cublasStatus_t status) {
    if (status != CUBLAS_STATUS_SUCCESS) {
        std::fprintf(stderr, "cuBLAS failed with status %d\n", static_cast<int>(status));
        std::exit(EXIT_FAILURE);
    }
}
#endif

int main(int argc, char* argv[]) {
    const bool check_only = argc == 2 && std::string_view(argv[1]) == "--check";
    if (argc != 1 && !check_only) {
        std::fprintf(stderr, "Usage: sgemm_baseline [--check]\n");
        return EXIT_FAILURE;
    }
    const auto naive = [](const float* a, const float* b, float* c, GemmShape shape) {
        const auto [m, n, k] = shape;
        const dim3 block(16, 16);
        const dim3 grid((n + block.x - 1) / block.x, (m + block.y - 1) / block.y);
        sgemm_naive<<<grid, block>>>(a, b, c, m, n, k);
        CUDA_CHECK(cudaGetLastError());
    };

#ifdef WITH_CUBLAS
    cublasHandle_t handle{};
    check_blas(cublasCreate(&handle));
    check_blas(cublasSetMathMode(handle, CUBLAS_PEDANTIC_MATH));
    const auto blas = [handle](const float* a, const float* b, float* c, GemmShape shape) {
        const auto [m, n, k] = shape;
        const float alpha = 1.0f, beta = 0.0f;
        // Reinterpret the row-major matrices as column-major transposes.
        check_blas(cublasSgemm(handle, CUBLAS_OP_N, CUBLAS_OP_N, n, m, k,
                              &alpha, b, n, a, k, &beta, c, n));
    };
#endif

    const auto verify = [&](GemmShape shape, bool benchmark) {
        bool valid = check_sgemm("naive", shape, benchmark, naive);
#ifdef WITH_CUBLAS
        valid = check_sgemm("cublas_pedantic", shape, benchmark, blas) && valid;
#endif
        return valid;
    };

    bool valid;
    if (check_only) {
        valid = verify({1, 1, 1}, false) && verify({1, 23, 5}, false) &&
                verify({19, 1, 7}, false) && verify({17, 23, 19}, false);
    } else {
        std::puts(kGemmCsvHeader);
        valid = verify({127, 251, 65}, true) && verify({256, 256, 256}, true);
    }
#ifdef WITH_CUBLAS
    check_blas(cublasDestroy(handle));
#endif
    return valid ? EXIT_SUCCESS : EXIT_FAILURE;
}
