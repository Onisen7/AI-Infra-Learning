# Day 18 · Global Memory 合并访问、对齐与向量化

通过同一逐元素变换隔离地址模式和向量化因素，为 SGEMM 的输入装载建立实验依据。当前 **GPU validation pending**。

## 1. Knowledge Framework

能从 warp 地址计算所覆盖的 sector，区分自然对齐与起点偏移，说明何时可安全使用 `float4`，并在性能口径一致的前提下选择对照组。

### 学习时间安排

| 环节 | 时间 | 产出 |
|---|---:|---|
| 地址和 sector | 75 分钟 | 手推三种访问模式 |
| 自然对齐与尾部 | 70 分钟 | 标注向量主体与标量尾部 |
| 源码阅读 | 50 分钟 | 追踪 SGEMM 向量地址 |
| 模型与 CUDA 实践 | 100 分钟 | 覆盖五组布局及哨兵 |
| 测量归因 | 75 分钟 | 比较逻辑带宽与 profiler 证据 |
| 自测 | 35 分钟 | 确定安全和有效性的验证方法 |

必做 405 分钟（6 小时 45 分钟）。选做 45 分钟，检查设备代码或计数器。

## 2. Fundamentals

对 `cudaMalloc` 返回的 32 字节对齐基址，以每个 lane 读一个 FP32 为例。在 32 字节 sector 地址模型下，warp 的连续地址 0 至 124 覆盖 4 个 sector；偏移 1 个元素后地址 4 至 128 覆盖 5 个；stride=4 时地址 0、16、32 等等覆盖 16 个。读取其他内存层的实际事务量需要工具验证。

**Alignment（对齐）** 对单个数据访问也有含义。基址加一个 FP32 的地址仍满足 float 的 4 字节对齐，但不能作为需要 16 字节自然对齐的 `float4`。四个元素不足时，逐个处理剩余位置。向量 load 是否减少指令及延迟取决于编译生成与具体设备。

## 3. Prerequisites

复习 [Day 3 的全局内存](../../01-GPU-Architecture/Day03/README.md) 与 [Day 16 的合作装载](../Day16/README.md)。解释行主序中 B 每行起始位置怎样随 N 变化。若期望每行块头都满足 16 字节对齐，检查 leading dimension 是否能被 4 整除。

## 4. Source Code Analysis

在 [SGEMM_CUDA 的 vectorize kernel](https://github.com/siboehm/SGEMM_CUDA/blob/5a7dcc513d951ba764d51bc9d587b3163f3a894d/src/kernels/6_kernel_vectorize.cuh) 找 `float4` 装载表达式，追踪每行地址和相邻向量索引。逐个检查它所依赖的对齐与完整片段条件。本课 [CUDA 示例](examples/alignment_access.cu) 是独立的 1D 诊断程序，包含尾部回退和全缓冲区校验。

## 5. Project Practice

用 [CPU 地址模型](examples/alignment_model.py) 验证三个 sector 数与长度为 7 的分组。GPU 版在相同 N 使用五种模式，读取和写入的逻辑元素个数相同。每轮先对拍数值和所有 padding 与尾部 guard。有 NVIDIA GPU、nvcc 和 C++17 时运行，或使用 [Colab](experiments/day18_colab.ipynb)。

```bash
python -B 04-Kernel-Optimization/Day18/examples/alignment_model.py
python -B -m unittest discover -s 04-Kernel-Optimization/Day18/tests -v
mkdir -p build/day18
nvcc -O3 -std=c++17 -lineinfo 04-Kernel-Optimization/Day18/examples/alignment_access.cu -o build/day18/alignment_access
./build/day18/alignment_access --check
./build/day18/alignment_access > build/day18/alignment.csv
```

## 6. Experimental Research

用 aligned/offset 配对比较起点偏移，用 aligned/stride4 比较数据布局，用 scalar_group_4/vector_float4 保持每线程粒度及 grid 相同。科学记录见 [实验报告](experiment_report.md)。

## 7. Research Extension

把向量装载移到矩阵上时，检查每一行内部地址、行距和尾部。对不满足条件的矩阵，可选标量回退或显式 padding，并重新衡量额外内存成本。

## 8. Assessment

验收条件为四项 CPU 测试通过，能手算 4/5/16 个 sector，八题答对至少六题。

1. 32 个连续 FP32 共多少字节？
2. 起点偏移一个 FP32 会怎样改变模型的 sector 数？
3. stride=4 的相邻线程字节距离是多少？
4. 为什么 `float4` 对起点的要求更强？
5. N=7 的向量主体和尾部各有几项？
6. 比较向量化自身时最接近的对照是哪两组？
7. 逻辑 GB/s 的分子包含 padding 吗？
8. 选什么证据确认向量 load 实际生成？

<details>
<summary>参考答案</summary>

1. 128 字节。
2. 从 4 个变为 5 个。
3. 16 字节。
4. `float4` 是 16 字节类型，自然对齐需要地址可被 16 整除。
5. 向量主体 4 项，标量尾部 3 项。
6. scalar_group_4 与 vector_float4。
7. 逻辑字节仅统计 N 个输入和 N 个输出。
8. 看该二进制对应的设备反汇编和指标，结合目标架构解释。

</details>

用 [研究题](research_questions.md) 和 [参考资料](references.md) 深入归因。
