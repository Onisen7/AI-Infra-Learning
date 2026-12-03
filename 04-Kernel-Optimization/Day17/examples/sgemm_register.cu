#include "../../Day15/examples/sgemm_benchmark.cuh"
#include "../../Day16/examples/sgemm_tiled.cuh"
#include "register_tiled.cuh"

#include <string_view>

template <int Rows>
void launch_register_rows(const float* a, const float* b, float* c, GemmShape shape) {
    const auto [m, n, k] = shape;
    const dim3 block(16, 8);
    const dim3 grid((n + 15) / 16, (m + 8 * Rows - 1) / (8 * Rows));
    sgemm_register_rows<Rows><<<grid, block>>>(a, b, c, m, n, k);
    CUDA_CHECK(cudaGetLastError());
}

bool verify(GemmShape shape, bool measure) {
    const auto launch_tiled = [](const float* a, const float* b, float* c, GemmShape dims) {
        const auto [m, n, k] = dims;
        sgemm_tiled<16><<<dim3((n + 15) / 16, (m + 15) / 16), dim3(16, 16)>>>(a, b, c, m, n, k);
        CUDA_CHECK(cudaGetLastError());
    };
    return check_sgemm("tiled_16", shape, measure, launch_tiled) &&
           check_sgemm("register_1", shape, measure, launch_register_rows<1>) &&
           check_sgemm("register_2", shape, measure, launch_register_rows<2>) &&
           check_sgemm("register_4", shape, measure, launch_register_rows<4>);
}

int main(int argc, char* argv[]) {
    const bool check = argc == 2 && std::string_view(argv[1]) == "--check";
    if (argc != 1 && !check) {
        std::fprintf(stderr, "Usage: sgemm_register [--check]\n");
        return EXIT_FAILURE;
    }
    if (check) {
        const bool valid = verify({1, 1, 1}, false) && verify({17, 23, 19}, false) &&
                           verify({33, 17, 9}, false) && verify({32, 16, 16}, false);
        return valid ? EXIT_SUCCESS : EXIT_FAILURE;
    }
    std::puts(kGemmCsvHeader);
    const bool valid = verify({127, 251, 65}, true) && verify({256, 256, 256}, true);
    return valid ? EXIT_SUCCESS : EXIT_FAILURE;
}
