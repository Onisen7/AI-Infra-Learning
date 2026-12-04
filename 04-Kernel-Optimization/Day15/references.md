# Day 15 · 参考资料

- [SGEMM_CUDA · 1_naive.cuh](https://github.com/siboehm/SGEMM_CUDA/blob/d668922980d06f4263a6b34201ab50ab28149af4/src/kernels/1_naive.cuh) 展示朴素逐输出矩阵乘法。本课独立实现并改变坐标映射。
- [NVIDIA cuBLAS · GEMM](https://docs.nvidia.com/cuda/cublas/index.html#cublas-t-gemm) 定义列主序、维度、leading dimension、α 和 β。
- [NVIDIA cuBLAS · Math modes](https://docs.nvidia.com/cuda/cublas/index.html#cublasmath-t) 用于定位 pedantic mode 和精度设置。
- [仓库的 kernel 计时模板](../../01-GPU-Architecture/kernel_timer.cuh) 用于验证预热次数、事件计时和中位数。
