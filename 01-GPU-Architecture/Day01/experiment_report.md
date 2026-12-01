
# Day 1 · CPU vs GPU Vector Add 实验报告

## Experiment Objective

比较 CPU PyTorch、GPU 数据驻留和 GPU 端到端三种耗时，分析规模变化与传输成本。

## Hypothesis

小规模下 Python/框架、启动和传输成本可能主导。规模增大、数据已驻留时，GPU 速度可能受内存带宽控制。拐点取决于 CPU、GPU、内存和软件栈。

## Hardware Environment

GPU 型号、显存、CPU 型号、内存和平台待记录。

## Software Environment

学习实验的 OS、Python、PyTorch 版本、CUDA 版本与驱动、NVCC、CPU 线程数及仓库提交待记录。Notebook 输出 GPU 环境信息。归档时在 Windows 上用 Zig 0.15.2 编译 C++，Python 验证使用 Python 3.12、NumPy 2.5.5 和 PyTorch 2.15.0。

## Implementation

[命令行脚本](experiments/cpu_gpu_benchmark.py) 和 [Colab Notebook](experiments/cpu_gpu_benchmark.ipynb) 使用同一实现。命令从 Day01 运行，需先按平台安装 PyTorch。GPU 端要求 CUDA 版 PyTorch 和兼容驱动。

```bash
python experiments/cpu_gpu_benchmark.py --cpu-only
python experiments/cpu_gpu_benchmark.py --require-cuda --output day01-measurement.csv
```

## Correctness Verification

用确定性整数序列构建独立参考，值范围使结果可在 FP32 中精确表示。验证 CPU、GPU 驻留及每次端到端返回值。验证与数据生成均在计时之外。

归档时，C++ 串行示例、NumPy 对照及 PyTorch 的 6 个默认 CPU 规模均通过正确性验证。CPU 路径生成的 CSV 保持 GPU 字段为空。

## Benchmark Methodology

采用 100、1 000、10 000、100 000、1 000 000、10 000 000 个元素。默认预热 5 轮、测量 15 轮、取中位数。CPU 默认一条 PyTorch 线程，可调 `--cpu-threads`。

| 路径 | 计时边界 | 解释与局限 |
|---|---|---|
| CPU | 主机 `perf_counter` 围住 PyTorch add，复用输出 | 包括框架调用开销，排除数据生成与分配，可受 CPU cache、线程数影响。 |
| GPU 驻留 | 同一 stream 上 CUDA Events 围住默认 20 次 add，间隔除以 20 | 复用设备输入和输出，排除复制和分配，可能包括排队内的间隔和缓存收益。该值描述连续调用的平均单次时间。 |
| GPU 端到端 | 用主机时钟围住 H2D、add、D2H，测量前同步 | `.cpu()` 返回可访问的主机结果，计时包含稳态 PyTorch 分配和框架成本，排除数据生成和首次 CUDA 上下文初始化。 |

如要估计单次调用与批处理的差异，额外用 `--gpu-batch 1` 运行。记录缓存复用、CPU 配置、数据复制路径和 GPU 时钟差异。

## Raw Results

原始学习实验 Pending。测量值和元数据留空于 [benchmark_results.csv](benchmark_results.csv)。新的运行可以保存独立 CSV，确认环境后再归档。

## Analysis

对 N 作对数横轴，纵轴用毫秒并标记三种计时边界。比较 GPU 驻留与端到端的差异，说明不同来源的耗时；两者的差值还包含调用路径和分配差异。

## Limitations

示例只涵盖连续 FP32 一维张量。不包含冷启动，使用的数据与缓冲区重复进入 cache。硬件不同会改变测量曲线。

## Conclusion

课程由学习者确认完成。真实 GPU 编译、运行和性能数据状态为 **GPU validation pending**。

## Future Work

改变 CPU 线程数、输入和输出驻留方式及 GPU 批量次数。分别测量复制开销和冷启动开销。
