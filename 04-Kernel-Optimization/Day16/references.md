# Day 16 · 参考资料

- [SGEMM_CUDA · shared memory blocking](https://github.com/siboehm/SGEMM_CUDA/blob/5a7dcc513d951ba764d51bc9d587b3163f3a894d/src/kernels/3_kernel_shared_mem_blocking.cuh) 展示共享数组、合作加载与同步。
- [CUDA Best Practices Guide · Shared Memory in Matrix Multiplication](https://docs.nvidia.com/cuda/cuda-c-best-practices-guide/index.html#shared-memory-in-matrix-multiplication-c-ab) 说明矩阵乘中如何共享输入并减少重复 global load。
- [仓库的基线与实验定义](../Day15/experiment_report.md) 提供本课沿用的参考、容差和计时规范。
