# Day 17 · 参考资料

- [SGEMM_CUDA · 1D blocktiling](https://github.com/siboehm/SGEMM_CUDA/blob/5a7dcc513d951ba764d51bc9d587b3163f3a894d/src/kernels/4_kernel_1D_blocktiling.cuh) 展示每线程多输出及 B 的本地复用。
- [CUDA Best Practices Guide · Register Pressure](https://docs.nvidia.com/cuda/cuda-c-best-practices-guide/index.html#register-pressure) 说明每块寄存器使用受每线程寄存器和线程数影响。
- [Day 15 的计时与精度](../Day15/experiment_report.md) 和 [Day 16 的共享分块](../Day16/experiment_report.md) 提供对照口径。
