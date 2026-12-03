# Day 11 · 朴素转置实验

## Experiment Objective

正确转置矩形及带 padding 的矩阵，测量选择读连续或写连续和改变 block size 的影响。

## Hypothesis

连续的一侧可能减少相应 warp 请求的 sector 数。实际耗时同时取决于跨步的一侧、缓存和所选择的线程布局。

## Hardware Environment

CPU 模型使用本地 Windows。实机时记录 GPU、compute capability、驱动、运行时平台、时钟与负载。

## Software Environment

CPU 用 Python 3.10+。CUDA 路径需要 nvcc、C++17 和 NVIDIA GPU。保存 `nvidia-smi`、`nvcc --version` 和 Git 版本。

## Implementation

[CPU 模型](examples/transpose_model.py) 和 [CUDA 模板](examples/transpose.cu) 计算相同的 T[c,r]，用不同的物理线程方向。运行入口与上传路径见 [Colab Notebook](experiments/day11_colab.ipynb)。

## Correctness Verification

CPU 用独立行列表转置作 oracle，检查非方阵、单行单列、尾块、非法 ld、短缓冲与两次转置。GPU 用唯一的 FP32 数据，同时验证所有有效索引和写回 padding/末尾守卫。

## Benchmark Methodology

形状为 73×130、1024×1537，交叉对照 read-major、write-major 与 16×8、32×8。各版使用相同 `lda=cols+3`、`ldt=rows+7`。先通过验证，再预热 5 次并同步，用 CUDA events 对每组 10 次发起计时。重复 7 组，取单次均摊毫秒中位数。准备、拷贝和对拍在设备计时之外。有效带宽可按 `8RC / (median_ms*1e6)` GB/s 估算。

## Raw Results

[结果表](benchmark_results.csv) 预填配置。实测字段保留空值，状态为 **GPU validation pending**。

## Analysis

先看正确性和 event 重复波动，再看不同方向的 L1/TEX、L2 与 DRAM 读写。用固定的矩形与 stride 解释 sector 和地址对齐。

## Limitations

本课对照无共享 tile 的朴素方案。带 padding、转置方向和 GPU 缓存特性都会影响性能，CPU 模型只验证布局与索引。

## Conclusion

本地 Windows 上的 4 项 CPU 测试通过。两种映射在 2×3 例子中均输出预期的 3×2 逻辑矩阵，守卫完整。Notebook 格式、代码语法和源码定位通过检查。设备编译、运行与 profiler 待验证。

## Future Work

在相同接口下增加 shared-memory tiled 版，独立比较 padding 与同步的成本。
