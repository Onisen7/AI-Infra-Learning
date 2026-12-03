#include <cuda_runtime.h>

#include <cstdint>

// A small disassembly probe: look for selection/predication or a real branch.
extern "C" __global__ void choose_short(const std::uint32_t* values,
                                         const std::uint32_t* flags,
                                         std::uint32_t* output, unsigned size) {
    const unsigned index = blockIdx.x * blockDim.x + threadIdx.x;
    if (index < size) {
        const std::uint32_t value = values[index];
        output[index] = flags[index] != 0 ? value + 1U : value - 1U;
    }
}
