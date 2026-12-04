# Day 12 参考资料

- [NVIDIA CUDA Samples · reduction_kernel.cu](https://github.com/NVIDIA/cuda-samples/blob/aeab82ff306b12ae980f40109d9b0152f77b1f12/cpp/2_Concepts_and_Techniques/reduction/reduction_kernel.cu)，重点查阅 warpReduceSum、共享合并及同步点。
- [CUDA Programming Guide · C/C++ Language Extensions](https://docs.nvidia.com/cuda/cuda-programming-guide/05-appendices/cpp-language-extensions.html)，核对 warp shuffle 的参与掩码。
- [CUDA Floating Point and IEEE 754](https://docs.nvidia.com/cuda/floating-point/index.html)，对照浮点次序与舍入。
