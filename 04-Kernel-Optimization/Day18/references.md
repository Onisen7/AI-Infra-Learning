# Day 18 · 参考资料

- [CUDA Best Practices Guide · Coalesced Access](https://docs.nvidia.com/cuda/cuda-c-best-practices-guide/index.html#coalesced-access-to-global-memory) 展示 32 字节事务口径、偏移和 stride。
- [CUDA Programming Guide · Writing SIMT Kernels](https://docs.nvidia.com/cuda/cuda-programming-guide/02-basics/writing-cuda-kernels.html) 说明全局内存访问的大小和自然对齐要求。
- [SGEMM_CUDA · vectorize kernel](https://github.com/siboehm/SGEMM_CUDA/blob/5a7dcc513d951ba764d51bc9d587b3163f3a894d/src/kernels/6_kernel_vectorize.cuh) 展示 tile 装载与写回的 `float4` 用法。
