
# Day 3 参考资料

- 对照 NVIDIA 的 32 B 扇区模型、连续未对齐访问、跨步访问与有效带宽定义。规则的架构前提见文档。 [CUDA C++ Best Practices Guide · Coalesced Access](https://docs.nvidia.com/cuda/cuda-c-best-practices-guide/index.html#coalesced-access-to-global-memory)
- 对照 NVIDIA 官方转置示例的 `copy`、`transposeNaive` 和 `transposeCoalesced` 三个 kernel。本课的跨步读取实验是独立实现。 [NVIDIA 源码 · transpose.cu](https://github.com/NVIDIA-developer-blog/code-samples/blob/master/series/cuda-cpp/transpose/transpose.cu)
- 原作者逐步说明了连续全局读取、跨步写回与用 shared memory 调整访问顺序的动机。 [Mark Harris · An Efficient Matrix Transpose in CUDA C/C++](https://developer.nvidia.com/blog/efficient-matrix-transpose-cuda-cc/)
- 阅读 L1/TEX、L2 和显存表格中的 Requests、Sectors 和 DRAM 流量口径，以及 profiler 重放的影响。 [Nsight Compute Profiling Guide](https://docs.nvidia.com/nsight-compute/ProfilingGuide/index.html)
