# Day 4 参考资料

- Shared Memory、tile、bank 和 padding 的原理，以及异步调度下的块内数据可见性。 [CUDA Programming Guide · Writing SIMT Kernels](https://docs.nvidia.com/cuda/cuda-programming-guide/02-basics/writing-cuda-kernels.html)
- `__syncthreads()` 的同步范围、条件一致性要求，以及 `__syncwarp()` 的参与掩码。 [CUDA 13.2.2 · C/C++ Language Extensions](https://docs.nvidia.com/cuda/archive/13.2.2/cuda-programming-guide/05-appendices/cpp-language-extensions.html)
- 固定版本的 `transposeCoalesced` 与 `transposeNoBankConflicts` 函数用于源码对照。Day 4 的 stencil 为独立实现。 [NVIDIA 源码 · transpose.cu](https://github.com/NVIDIA-developer-blog/code-samples/blob/1c96aecd493aad0a8d1b4b64ddf12bc430af63c2/series/cuda-cpp/transpose/transpose.cu)
- 共享内存的 Racecheck、同步的 Synccheck 与越界的 Memcheck。 [Compute Sanitizer](https://docs.nvidia.com/compute-sanitizer/ComputeSanitizer/index.html)
- 共享内存 Workload 表、请求和 wavefront 指标，以及性能计数条件。 [Nsight Compute Profiling Guide](https://docs.nvidia.com/nsight-compute/ProfilingGuide/index.html)
