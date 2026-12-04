# Day 6 · Reduction 基础实验报告

## Experiment Objective

覆盖奇数和不满块的 FP32 加法归约，区分块内 partial 的设备时间与主机完成全局求和的工作。

## Hypothesis

补 0 允许不满块使用同一棵树。树形和串行次序在高动态范围数据上可能得出不同的舍入结果。

## Hardware Environment

本地 Windows 用 CPU 验证教学模型。真实 NVIDIA GPU 型号、compute capability、驱动和时钟在 Colab 或其他 GPU 机器实测时记录。

## Software Environment

CPU 测试使用 Python 3.12 标准库，代码支持 Python 3.10+。GPU 路径使用 CUDA Toolkit、nvcc 和 C++17。运行前保存 `nvidia-smi`、`nvcc --version` 与提交号。

## Implementation

输入装入共享 tile，块内采用递减 stride，thread 0 输出一个 partial。主机读取 partial 后用 double 合并。

入口为 [本地模型](examples/reduction_model.py)、[CUDA 示例](examples/reduction.cu) 和 [Colab Notebook](experiments/day06_colab.ipynb)。

## Correctness Verification

检查 N=1、3、127、128、129、1003 的每块数组切片与全局和。使用小整数使这批输入的 FP32 中间结果可精确表示。CPU 对照额外测空向量、全负输入、非法块大小及浮点反例。

## Benchmark Methodology

设备计时只围住 reduce_blocks 的 launch 批次。N=1003 和 N=1048576，B=128。主机合并、H2D/D2H 和比较在窗口外。另单独测 CPU FP32 次序差，用 math.fsum 作高精度参考并记录绝对误差。

共享计时器先预热 5 次并同步，再用 CUDA Events 收集 7 组样本，每组 10 次，取单次均摊毫秒的中位数。

## Raw Results

[记录表](benchmark_results.csv) 仅保留预填的配置或阶段。真实运行时从 Notebook 下载原始 CSV 与运行环境，避免把模型结果填进 GPU 字段。**GPU validation pending**。

## Analysis

CPU 实际运行三项反例得到串行 0、块树 1、math.fsum 参考 1。块间完成需要同步边界，不能把 partial kernel 的毫秒说成全设备归约时延。

## Limitations

GPU 夹具不包含 NaN、Inf、高动态范围数据或跨块舍入压力。CPU 模型没有设备同步。

## Conclusion

本课 4 项 CPU 单元测试通过。真实 CUDA 编译、实机对拍与本课的设备观测仍为 Pending。

## Future Work

实现递归的设备端归约或对照 CUB；定义通用数值容差并为极端幅度单独建组。
