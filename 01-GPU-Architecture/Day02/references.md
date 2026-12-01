
# Day 2 参考资料

## 官方文档

- CUDA Programming Guide 用于核对 thread、block、grid、warp 和 SIMT kernel。[CUDA Programming Guide](https://docs.nvidia.com/cuda/cuda-programming-guide/)
- CUDA C++ Best Practices Guide 用于核对有效带宽的统计口径，以及 occupancy 的实践建议。[CUDA C++ Best Practices Guide](https://docs.nvidia.com/cuda/cuda-c-best-practices-guide/)
- Turing Tuning Guide 提供该架构的 SM、warp 调度和资源限制案例。使用其他 GPU 时应查询对应设备。[Turing Tuning Guide](https://docs.nvidia.com/cuda/turing-tuning-guide/)
- CUDA Runtime API 用于核对设备属性、事件同步与驻留块数估算。[CUDA Runtime API](https://docs.nvidia.com/cuda/cuda-runtime-api/) · [Occupancy](https://docs.nvidia.com/cuda/cuda-runtime-api/group__CUDART__OCCUPANCY.html) · [Events](https://docs.nvidia.com/cuda/cuda-runtime-api/group__CUDART__EVENT.html)
- Numba CUDA 文档说明环境变量、模拟器适用范围及调试方法。[CUDA Simulator](https://nvidia.github.io/numba-cuda/user/simulator.html)

## 开源项目

- GPU-Puzzles 的项目页面给出 Map、Zip 和多块练习。此仓库示例用 Numba CUDA 自主实现同类练习。[GPU-Puzzles](https://github.com/srush/GPU-Puzzles)
- NVIDIA CUDA Samples 用于后续对照编程模式和硬件查询。[NVIDIA CUDA Samples](https://github.com/NVIDIA/cuda-samples)
- GPU MODE 的课程仓库用于后续学习实测、性能分析与高性能 kernel。[GPU MODE Lectures](https://github.com/gpu-mode/lectures)
