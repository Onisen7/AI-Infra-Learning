#include "../../Day15/examples/sgemm_benchmark.cuh"
#include "../../Day15/examples/sgemm_naive.cuh"
#include "sgemm_tiled.cuh"

#include <string_view>

template <int Tile>
void launch_tiled(const float* a, const float* b, float* c, GemmShape shape) {
    const auto [m, n, k] = shape;
    sgemm_tiled<Tile><<<dim3((n + Tile - 1) / Tile, (m + Tile - 1) / Tile), dim3(Tile, Tile)>>>(
        a, b, c, m, n, k);
    CUDA_CHECK(cudaGetLastError());
}

void launch_naive(const float* a, const float* b, float* c, GemmShape shape) {
    const auto [m, n, k] = shape;
    const dim3 block(16, 16), grid((n + 15) / 16, (m + 15) / 16);
    sgemm_naive<<<grid, block>>>(a, b, c, m, n, k);
    CUDA_CHECK(cudaGetLastError());
}

bool verify(GemmShape shape, bool benchmark) {
    return check_sgemm("naive", shape, benchmark, launch_naive) &&
           check_sgemm("tiled_8", shape, benchmark, launch_tiled<8>) &&
           check_sgemm("tiled_16", shape, benchmark, launch_tiled<16>);
}

int main(int argc, char* argv[]) {
    const bool check_only = argc == 2 && std::string_view(argv[1]) == "--check";
    if (argc != 1 && !check_only) {
        std::fprintf(stderr, "Usage: sgemm_tiling [--check]\n");
        return EXIT_FAILURE;
    }
    if (check_only) {
        const bool valid = verify({1, 1, 1}, false) && verify({3, 5, 31}, false) &&
                           verify({17, 23, 19}, false) && verify({16, 16, 16}, false);
        return valid ? EXIT_SUCCESS : EXIT_FAILURE;
    }
    std::puts(kGemmCsvHeader);
    const bool valid = verify({127, 251, 65}, true) && verify({256, 256, 256}, true);
    return valid ? EXIT_SUCCESS : EXIT_FAILURE;
}
