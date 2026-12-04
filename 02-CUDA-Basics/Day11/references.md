# Day 11 参考资料

- [NVIDIA 源码 · transpose.cu](https://github.com/NVIDIA-developer-blog/code-samples/blob/1c96aecd493aad0a8d1b4b64ddf12bc430af63c2/series/cuda-cpp/transpose/transpose.cu)，对照 transposeNaive 与 transposeCoalesced。
- [Mark Harris · An Efficient Matrix Transpose in CUDA C/C++](https://developer.nvidia.com/blog/efficient-matrix-transpose-cuda-cc/)，阅读朴素转置和 tiled 转置的全局读写说明。
- [CUDA C++ Best Practices Guide · Coalesced Access](https://docs.nvidia.com/cuda/cuda-c-best-practices-guide/index.html#coalesced-access-to-global-memory)，按 warp 地址请求和层级解释性能。
