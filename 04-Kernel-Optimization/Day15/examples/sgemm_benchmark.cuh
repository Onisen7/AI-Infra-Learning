#pragma once

#include "../../../01-GPU-Architecture/kernel_timer.cuh"

#include <cstdio>
#include <limits>
#include <vector>

struct GemmShape {
    int m;
    int n;
    int k;
};

inline constexpr const char* kGemmCsvHeader =
    "mode,m,n,k,device_median_ms,gflops,max_abs_error";

template <typename Launch>
bool check_sgemm(const char* name, GemmShape shape, bool benchmark, Launch launch) {
    const auto [m, n, k] = shape;
    std::vector<float> a(m * k), b(k * n), c(m * n, std::numeric_limits<float>::quiet_NaN());
    for (int i = 0; i < m * k; ++i) {
        a[i] = static_cast<float>(i % 31 - 15) / 13.0f;
    }
    for (int i = 0; i < k * n; ++i) {
        b[i] = static_cast<float>(i % 29 - 14) / 17.0f;
    }
    float *da = nullptr, *db = nullptr, *dc = nullptr;
    CUDA_CHECK(cudaMalloc(&da, a.size() * sizeof(float)));
    CUDA_CHECK(cudaMalloc(&db, b.size() * sizeof(float)));
    CUDA_CHECK(cudaMalloc(&dc, c.size() * sizeof(float)));
    CUDA_CHECK(cudaMemcpy(da, a.data(), a.size() * sizeof(float), cudaMemcpyHostToDevice));
    CUDA_CHECK(cudaMemcpy(db, b.data(), b.size() * sizeof(float), cudaMemcpyHostToDevice));
    CUDA_CHECK(cudaMemcpy(dc, c.data(), c.size() * sizeof(float), cudaMemcpyHostToDevice));

    const auto run = [&] { launch(da, db, dc, shape); };
    run();
    CUDA_CHECK(cudaDeviceSynchronize());
    CUDA_CHECK(cudaMemcpy(c.data(), dc, c.size() * sizeof(float), cudaMemcpyDeviceToHost));

    bool valid = true;
    double max_error = 0.0;
    // Bound summation error by the sum of absolute products as well as K.
    const double rounding = 2.0 * k * std::numeric_limits<float>::epsilon();
    for (int row = 0; row < m && valid; ++row) {
        for (int col = 0; col < n; ++col) {
            double reference = 0.0;
            double scale = 0.0;
            for (int inner = 0; inner < k; ++inner) {
                const double term = static_cast<double>(a[row * k + inner]) * b[inner * n + col];
                reference += term;
                scale += std::abs(term);
            }
            const double error = std::abs(c[row * n + col] - reference);
            if (!std::isfinite(error) || error > 1e-6 + rounding * scale) {
                std::fprintf(stderr, "%s mismatch at (%d, %d): %g vs %g\n",
                             name, row, col, c[row * n + col], reference);
                valid = false;
                break;
            }
            max_error = std::max(max_error, error);
        }
    }

    if (valid && benchmark) {
        const double ms = median_kernel_ms(run);
        const double gflops = 2.0 * m * n * k / (ms * 1e6);
        std::printf("%s,%d,%d,%d,%.8f,%.4f,%.9g\n", name, m, n, k, ms, gflops, max_error);
    } else if (valid) {
        std::printf("PASS: %s M=%d N=%d K=%d\n", name, m, n, k);
    }

    CUDA_CHECK(cudaFree(dc));
    CUDA_CHECK(cudaFree(db));
    CUDA_CHECK(cudaFree(da));
    return valid;
}
