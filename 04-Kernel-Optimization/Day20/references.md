# Day 20 · 参考资料

- [SGEMM_CUDA · Autotuned kernel](https://github.com/siboehm/SGEMM_CUDA/blob/5a7dcc513d951ba764d51bc9d587b3163f3a894d/src/kernels/9_kernel_autotuned.cuh) 定义参数化实现和 launch bounds。
- [Triton 官方 · triton.autotune](https://triton-lang.org/main/python-api/generated/triton.autotune.html) 给出候选 `configs`、输入 `key` 和可选预热机制。
- [Day 15 参考与计时](../Day15/experiment_report.md) 描述复用的 FP32 校验和 CUDA events。
