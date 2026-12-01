"""Learning implementation for the zip exercise."""

import numpy as np
from numba import cuda


@cuda.jit
def zip_add(a, b, output, count):
    index = cuda.grid(1)  # blockIdx.x * blockDim.x + threadIdx.x
    if index < count:
        output[index] = a[index] + b[index]


@cuda.jit
def zip_multiply(a, b, output, count):
    index = cuda.grid(1)
    if index < count:
        output[index] = a[index] * b[index]


def main():
    threads = 32
    for count in (1, 32, 37, 65):
        # The nonmultiples launch extra threads that must skip the tail.
        a = np.arange(count, dtype=np.int32) - 17
        blocks = (count + threads - 1) // threads
        b = 7 - a
        device_a, device_b = cuda.to_device(a), cuda.to_device(b)
        device_output = cuda.device_array(count, dtype=a.dtype)
        zip_add[blocks, threads](device_a, device_b, device_output, count)
        np.testing.assert_array_equal(device_output.copy_to_host(), a + b)

        zip_multiply[blocks, threads](device_a, device_b, device_output, count)
        np.testing.assert_array_equal(device_output.copy_to_host(), a * b)
    print("zip: PASS (1, 32, 37, 65 elements)")


if __name__ == "__main__":
    main()
