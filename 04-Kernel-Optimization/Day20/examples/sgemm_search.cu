#include "../../Day15/examples/sgemm_benchmark.cuh"
#include "../../Day16/examples/sgemm_tiled.cuh"
#include "../../Day17/examples/register_tiled.cuh"

#include <string_view>

template <int Tile>
void launch_tiled(const float* a, const float* b, float* c, GemmShape shape) {
    const auto [m, n, k] = shape;
    const dim3 block(Tile, Tile), grid((n + Tile - 1) / Tile, (m + Tile - 1) / Tile);
    sgemm_tiled<Tile><<<grid, block>>>(a, b, c, m, n, k);
    CUDA_CHECK(cudaGetLastError());
}

template <int Rows>
void launch_register(const float* a, const float* b, float* c, GemmShape shape) {
    const auto [m, n, k] = shape;
    const dim3 block(16, 8), grid((n + 15) / 16, (m + 8 * Rows - 1) / (8 * Rows));
    sgemm_register_rows<Rows><<<grid, block>>>(a, b, c, m, n, k);
    CUDA_CHECK(cudaGetLastError());
}

bool verify_candidates(GemmShape shape, bool measure) {
    return check_sgemm("tiled_8", shape, measure, launch_tiled<8>) &&
           check_sgemm("tiled_16", shape, measure, launch_tiled<16>) &&
           check_sgemm("register_2", shape, measure, launch_register<2>) &&
           check_sgemm("register_4", shape, measure, launch_register<4>);
}

int main(int argc, char* argv[]) {
    const bool check = argc == 2 && std::string_view(argv[1]) == "--check";
    if (argc != 1 && !check) {
        std::fprintf(stderr, "Usage: sgemm_search [--check]\n");
        return EXIT_FAILURE;
    }
    if (check) {
        const bool valid = verify_candidates({1, 1, 1}, false) &&
                           verify_candidates({33, 17, 19}, false);
        return valid ? EXIT_SUCCESS : EXIT_FAILURE;
    }
    std::puts(kGemmCsvHeader);
    constexpr GemmShape shapes[] = {{64, 64, 64}, {127, 251, 65}, {16, 512, 128}, {256, 256, 256}};
    for (const GemmShape dims : shapes) {
        if (!verify_candidates(dims, true)) {
            return EXIT_FAILURE;
        }
    }
    return EXIT_SUCCESS;
}
