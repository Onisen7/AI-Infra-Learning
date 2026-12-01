
# Day 1 参考资料

- NVIDIA CUDA Programming Guide 的编程模型和 SIMT kernel 章节用于核对设备、线程组织、异步执行和 C++ kernel 机制。[Programming Model](https://docs.nvidia.com/cuda/cuda-programming-guide/01-introduction/programming-model.html) · [Writing SIMT Kernels](https://docs.nvidia.com/cuda/cuda-programming-guide/02-basics/writing-cuda-kernels.html)
- NVIDIA CUDA C++ Best Practices Guide 的性能度量章节用于核对计时、有效带宽和主机/设备传输。[Performance Metrics](https://docs.nvidia.com/cuda/cuda-c-best-practices-guide/#performance-metrics)
- CUDA Runtime API 用于查找内存操作及 CUDA 错误接口。[CUDA Runtime API](https://docs.nvidia.com/cuda/cuda-runtime-api/)
- PyTorch Event 文档用于核对 stream 上记录、同步和事件耗时。[torch.cuda.Event](https://docs.pytorch.org/docs/stable/generated/torch.cuda.Event.html)
- Roofline 的原始论文是 Williams、Waterman、Patterson 的 *Roofline: An Insightful Visual Performance Model for Multicore Architectures*（2009）。[论文 DOI](https://doi.org/10.1145/1498765.1498785)
- 开源练习入口及逐元素操作的背景。[GPU-Puzzles](https://github.com/srush/GPU-Puzzles)
