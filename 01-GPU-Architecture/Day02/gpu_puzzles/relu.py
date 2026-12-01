"""Learning implementation for the relu exercise."""

import numpy as np
from numba import cuda


@cuda.jit
def relu(a, output, count):
    index = cuda.grid(1)  # blockIdx.x * blockDim.x + threadIdx.x
    if index < count:
        output[index] = max(a[index], 0)


def main():
    threads = 32
    for count in (1, 32, 37, 65):
        # The nonmultiples launch extra threads that must skip the tail.
        a = np.arange(count, dtype=np.int32) - 17
        blocks = (count + threads - 1) // threads
        device_output = cuda.device_array(count, dtype=a.dtype)
        relu[blocks, threads](cuda.to_device(a), device_output, count)
        np.testing.assert_array_equal(device_output.copy_to_host(), np.maximum(a, 0))
    print("relu: PASS (1, 32, 37, 65 elements)")


if __name__ == "__main__":
    main()
