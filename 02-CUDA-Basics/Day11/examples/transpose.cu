#include "../../../01-GPU-Architecture/kernel_timer.cuh"

#include <string_view>
#include <vector>

constexpr float guard = -9999.0f;

template <bool read_major>
__global__ void transpose(const float* input, float* output, unsigned rows, unsigned cols,
                          unsigned lda, unsigned ldt) {
    const unsigned x = blockIdx.x * blockDim.x + threadIdx.x;
    const unsigned y = blockIdx.y * blockDim.y + threadIdx.y;
    const unsigned row = read_major ? y : x;
    const unsigned col = read_major ? x : y;
    if (row < rows && col < cols) {
        output[col * ldt + row] = input[row * lda + col];
    }
}

bool run_case(unsigned rows, unsigned cols, bool benchmark) {
    const unsigned lda = cols + 3, ldt = rows + 7;
    std::vector<float> input(rows * lda, guard);
    std::vector<float> output(cols * ldt + 1, guard), expected(output);
    for (unsigned r = 0; r < rows; ++r) {
        for (unsigned c = 0; c < cols; ++c) {
            const float value = static_cast<float>(r * cols + c);
            input[r * lda + c] = value;
            expected[c * ldt + r] = value;
        }
    }
    float *da = nullptr, *dt = nullptr;
    const auto bytes_in = input.size() * sizeof(float);
    const auto bytes_out = output.size() * sizeof(float);
    CUDA_CHECK(cudaMalloc(&da, bytes_in));
    CUDA_CHECK(cudaMalloc(&dt, bytes_out));
    CUDA_CHECK(cudaMemcpy(da, input.data(), bytes_in, cudaMemcpyHostToDevice));

    bool valid = true;
    for (const unsigned block_x : {16U, 32U}) {
        constexpr unsigned block_y = 8;
        const dim3 block(block_x, block_y);
        for (const bool read_major : {true, false}) {
            const unsigned width = read_major ? cols : rows;
            const unsigned height = read_major ? rows : cols;
            const dim3 grid((width + block_x - 1) / block_x, (height + block_y - 1) / block_y);
            const char* mode = read_major ? "read-major" : "write-major";
            const auto launch = [&] {
                if (read_major) {
                    transpose<true><<<grid, block>>>(da, dt, rows, cols, lda, ldt);
                } else {
                    transpose<false><<<grid, block>>>(da, dt, rows, cols, lda, ldt);
                }
                CUDA_CHECK(cudaGetLastError());
            };
            std::fill(output.begin(), output.end(), guard);
            CUDA_CHECK(cudaMemcpy(dt, output.data(), bytes_out, cudaMemcpyHostToDevice));
            launch();
            CUDA_CHECK(cudaDeviceSynchronize());
            CUDA_CHECK(cudaMemcpy(output.data(), dt, bytes_out, cudaMemcpyDeviceToHost));
            if (output != expected) {
                std::fprintf(stderr, "Incorrect output or padding: %ux%u %s %ux%u\n",
                             rows, cols, mode, block.x, block.y);
                valid = false;
                break;
            }
            if (benchmark) {
                std::printf("%u,%u,%s,%u,%u,%.8f,pass\n",
                            rows, cols, mode, block.x, block.y, median_kernel_ms(launch));
            } else {
                std::printf("PASS: %ux%u %s %ux%u\n", rows, cols, mode, block.x, block.y);
            }
        }
        if (!valid) {
            break;
        }
    }
    CUDA_CHECK(cudaFree(dt));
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
        if (!run_case(1, 1, false) || !run_case(1, 17, false) || !run_case(19, 1, false) ||
            !run_case(9, 17, false) || !run_case(73, 130, false)) {
            return EXIT_FAILURE;
        }
    } else {
        std::puts("rows,cols,layout,block_x,block_y,median_ms,verification");
        if (!run_case(73, 130, true) || !run_case(1024, 1537, true)) {
            return EXIT_FAILURE;
        }
    }
    return EXIT_SUCCESS;
}
