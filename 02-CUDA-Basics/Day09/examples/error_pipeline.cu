#include "../../../01-GPU-Architecture/cuda_check.cuh"

#include <array>
#include <string_view>

__global__ void add_three(int* values, unsigned size) {
    const unsigned index = blockIdx.x * blockDim.x + threadIdx.x;
    if (index < size) {
        values[index] += 3;
    }
}

bool check_invalid_launch() {
    // A zero-thread block is rejected before the kernel can access memory.
    // Even the kernel's size is zero here, so its guard rejects all accesses.
    add_three<<<1, 0>>>(nullptr, 0);
    const cudaError_t status = cudaGetLastError();
    if (status != cudaErrorInvalidConfiguration) {
        std::fprintf(stderr, "Expected invalid launch, observed %s\n", cudaGetErrorName(status));
        return false;
    }
    std::printf("invalid-launch,launch-check,%s\n", cudaGetErrorName(status));
    CUDA_CHECK(cudaPeekAtLastError()); // Last-error slot was read and reset above.
    return true;
}

bool check_normal_pipeline() {
    std::array<int, 5> host{2, -3, 5, 0, -7};
    const std::array<int, 5> expected{5, 0, 8, 3, -4};
    constexpr unsigned size = 5;
    constexpr unsigned threads = 32;
    constexpr auto bytes = size * sizeof(int);
    int* device = nullptr;

    CUDA_CHECK(cudaMalloc(&device, bytes));
    CUDA_CHECK(cudaMemcpy(device, host.data(), bytes, cudaMemcpyHostToDevice));
    std::puts("normal,h2d,pass");
    add_three<<<1, threads>>>(device, size);
    CUDA_CHECK(cudaGetLastError());
    std::puts("normal,launch-check,pass");
    CUDA_CHECK(cudaDeviceSynchronize());
    std::puts("normal,synchronize,pass");
    CUDA_CHECK(cudaMemcpy(host.data(), device, bytes, cudaMemcpyDeviceToHost));
    CUDA_CHECK(cudaFree(device));
    if (host != expected) {
        std::fprintf(stderr, "Unexpected payload after D2H\n");
        return false;
    }
    std::puts("normal,d2h-and-verify,pass");
    return true;
}

int main(int argc, char** argv) {
    const std::string_view mode = argc == 2 ? argv[1] : "";
    if (argc > 2 || (argc == 2 && mode != "--check" && mode != "--invalid-launch")) {
        std::fprintf(stderr, "Usage: %s [--check|--invalid-launch]\n", argv[0]);
        return EXIT_FAILURE;
    }
    int device = 0;
    CUDA_CHECK(cudaGetDevice(&device));
    std::puts("case,stage,observed_status");
    const bool ok = mode == "--invalid-launch" ? check_invalid_launch()
                   : check_normal_pipeline() && (mode != "--check" || check_invalid_launch());
    return ok ? EXIT_SUCCESS : EXIT_FAILURE;
}
