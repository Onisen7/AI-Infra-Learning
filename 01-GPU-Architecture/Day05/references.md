# Day 5 参考资料

- 对照 Warp 级控制流、条件一致性与短分支谓词化。 [CUDA C++ Best Practices Guide · Control Flow Instructions](https://docs.nvidia.com/cuda/cuda-c-best-practices-guide/index.html#control-flow-instructions)
- 查阅 SIMT、warp 线程调度及 CUDA kernel 的参与条件。 [CUDA Programming Guide · Writing SIMT Kernels](https://docs.nvidia.com/cuda/cuda-programming-guide/02-basics/writing-cuda-kernels.html)
- 定位样例中的 `tiled_partition`、`binary_partition`、子组规约和父 tile 同步。 [NVIDIA CUDA Samples · binaryPartitionCG.cu](https://github.com/NVIDIA/cuda-samples/blob/aeab82ff306b12ae980f40109d9b0152f77b1f12/cpp/3_CUDA_Features/binaryPartitionCG/binaryPartitionCG.cu)
- 核对 `-ptx`、`-cubin` 和 GPU architecture 选项。 [NVIDIA CUDA Compiler Driver NVCC](https://docs.nvidia.com/cuda/cuda-compiler-driver-nvcc/index.html)
- 对照 `cuobjdump -sass`，区分 PTX 与目标架构机器指令。 [CUDA Binary Utilities · cuobjdump](https://docs.nvidia.com/cuda/cuda-binary-utilities/#cuobjdump)
- 定位 SourceCounters、分支及每条指令的线程统计，了解 profiler 重放和采样条件。 [Nsight Compute Profiling Guide](https://docs.nvidia.com/nsight-compute/ProfilingGuide/)
