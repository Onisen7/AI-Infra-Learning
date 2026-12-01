
# Day 2 · Block Size Benchmark 实验报告

## Experiment Objective

在同一设备与 FP32 Vector Add kernel 上，观察 Block Size 如何影响理论 occupancy 和逻辑有效带宽。

## Hypothesis

Warp 的整数倍可以减少部分空 lane。更大的块改变调度灵活性与资源分配，理论 occupancy 和表现可能出现非单调关系。

## Hardware Environment

GPU 型号、compute capability、SM 数量、显存和 CPU 待记录。`device_info` 可读取设备限制，另记机器平台与 GPU 型号。

## Software Environment

OS、驱动发行版本和仓库提交待记录。Benchmark 输出 driver API、runtime API 和 nvcc 编译器版本。可用 `nvidia-smi` 获取驱动发行版本。

## Implementation

[CUDA benchmark](experiments/block_benchmark.cu) 支持默认运行、规模扫描和 warp 边界扫描。[Colab Notebook](experiments/day02_colab.ipynb) 可编译本课所有 CUDA C++ 示例。从 Day02 运行：

```bash
mkdir -p bin
nvcc -O3 -std=c++17 experiments/block_benchmark.cu -o bin/block_benchmark
bin/block_benchmark
bin/block_benchmark --sweep
bin/block_benchmark --warp-boundaries
bin/block_benchmark --sweep --warp-boundaries
```

默认 N=2²²，线程块为 16、32、64、128、256、512、1024。规模扫描使用 2¹⁰、2¹⁶、2²⁰、2²²、2²⁴。边界扫描使用 31、32、33、63、64、65、127、128、129、255、256、257。两选项可组合。

## Correctness Verification

验证设备的最大块与 grid、kernel 的最大线程数及可驻留块数。每组执行前用 NaN 填充输出，测量后把输出复制至主机，逐个元素与 CPU 加法比较。确定性输入使 FP32 可精确表示结果。

归档时在 Windows、Python 3.12、NumPy 2.5.5 和 Numba 0.68.1 下通过 CUDA Simulator 验证 Map、Zip 加法、Zip 乘法和 ReLU。各运算覆盖长度 1、32、37、65。CUDA C++ 已进行索引、边界、API 错误处理和计时静态检查。

## Benchmark Methodology

每组预热 5 次并同步。用 CUDA Events 测 15 批，每批 20 次 kernel。同步终止 event 后，计算每批的平均单次时间并取 15 个样本的中位数。分配、复制和 CPU 验证在计时之外。逻辑字节数为 12N，`GB/s = 12N / (median_ms × 1e6)`。用 `cudaOccupancyMaxActiveBlocksPerMultiprocessor` 获取单个 SM 的最大可驻留块数，乘上每块 warp 数（向上取整）再除以每 SM 最大 warp 数，输出百分比。

## Raw Results

[结果表](benchmark_results.csv) 的默认 N 和 Block Size 已预填，测量和验证字段 Pending。进阶实验要保留参数和环境信息。

## Analysis

用 Block Size 为横轴分别画 median_ms、逻辑带宽和理论 occupancy。跨 warp 边界时观察活跃 lane、驻留上限和带宽是否同时变化。以 Nsight Compute 的内存和 scheduler 指标检验原因。

## Limitations

同一数据多次重复可能命中 L2，小 N 也可能使最后一波工作覆盖不足。理论 occupancy 对长时间且工作充足的情况才有参考价值。采样可能受热状态、时钟和共享环境噪声影响。

## Conclusion

真实 GPU 编译、运行、设备查询和性能测量均为 **GPU validation pending**。

## Future Work

改变候选顺序并做多组重复，比较逻辑带宽与实际 DRAM 事务。把结果用于简单的 Block Size Auto-tuning，验证最优选项是否随 N 或设备改变。
