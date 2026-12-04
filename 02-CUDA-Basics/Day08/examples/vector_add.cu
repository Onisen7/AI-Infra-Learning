#include "../../../01-GPU-Architecture/kernel_timer.cuh"
#include "vector_add_solution.cu"

#include <chrono>
#include <limits>
#include <string_view>
#include <vector>

bool run_case(int size, bool benchmark) {
    const auto count = static_cast<std::size_t>(size) + 1;
    const auto bytes = count * sizeof(float);
    std::vector<float> a(count), b(count), c(count, std::numeric_limits<float>::quiet_NaN());
    for (int i = 0; i < size; ++i) {
        a[i] = static_cast<float>(i % 31 - 14) / 4;
        b[i] = static_cast<float>(i % 17 - 8) / 8;
    }
    float *da = nullptr, *db = nullptr, *dc = nullptr;
    CUDA_CHECK(cudaMalloc(&da, bytes));
    CUDA_CHECK(cudaMalloc(&db, bytes));
    CUDA_CHECK(cudaMalloc(&dc, bytes));
    CUDA_CHECK(cudaMemcpy(da, a.data(), bytes, cudaMemcpyHostToDevice));
    CUDA_CHECK(cudaMemcpy(db, b.data(), bytes, cudaMemcpyHostToDevice));
    CUDA_CHECK(cudaMemcpy(dc, c.data(), bytes, cudaMemcpyHostToDevice));

    const auto launch = [&] {
        launch_add(da, db, dc, size);
        CUDA_CHECK(cudaGetLastError());
    };
    solve(da, db, dc, size);
    CUDA_CHECK(cudaMemcpy(c.data(), dc, bytes, cudaMemcpyDeviceToHost));
    bool valid = std::isnan(c[size]);
    for (int i = 0; i < size && valid; ++i) {
        valid = c[i] == a[i] + b[i];
    }
    if (!valid) {
        std::fprintf(stderr, "Vector add mismatch or guard overwritten: N=%d\n", size);
    } else if (benchmark) {
        const double device_ms = median_kernel_ms(launch);
        std::array<double, 7> host_us{};
        for (double& sample : host_us) {
            const auto start = std::chrono::steady_clock::now();
            launch();
            CUDA_CHECK(cudaDeviceSynchronize());
            const auto stop = std::chrono::steady_clock::now();
            sample = std::chrono::duration<double, std::micro>(stop - start).count();
        }
        std::sort(host_us.begin(), host_us.end());
        std::printf("%d,%.8f,%.6f,pass\n", size, device_ms, host_us[host_us.size() / 2]);
    } else {
        std::printf("PASS: N=%d and output guard\n", size);
    }
    CUDA_CHECK(cudaFree(dc));
    CUDA_CHECK(cudaFree(db));
    CUDA_CHECK(cudaFree(da));
    return valid;
}

int main(int argc, char** argv) {
    const bool check = argc == 2 && std::string_view(argv[1]) == "--check";
    if (argc != 1 && !check) {
        std::fprintf(stderr, "Usage: %s [--check]\n", argv[0]);
        return EXIT_FAILURE;
    }
    if (check) {
        for (const int size : {0, 1, 127, 128, 129, 1003}) {
            if (!run_case(size, false)) {
                return EXIT_FAILURE;
            }
        }
    } else {
        std::puts("size,device_median_ms,host_synchronized_median_us,verification");
        for (const int size : {1, 128, 1024, 1 << 20}) {
            if (!run_case(size, true)) {
                return EXIT_FAILURE;
            }
        }
    }
    return EXIT_SUCCESS;
}
