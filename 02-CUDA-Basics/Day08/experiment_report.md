# Day 8 · LeetGPU 入门与测试实验报告

## Experiment Objective

用可提交的 Vector Add 探索平台接口、本地边界测试和不同向量长度的启动影响。

## Hypothesis

极小 N 的调用时间里固定开销占比可能更高。较大 N 的逐元素加法可能更多受数据移动影响。

## Hardware Environment

本地 Windows 用 CPU 验证教学模型。真实 NVIDIA GPU 型号、compute capability、驱动和时钟在 Colab 或其他 GPU 机器实测时记录。

## Software Environment

CPU 测试使用 Python 3.12 标准库，代码支持 Python 3.10+。GPU 路径使用 CUDA Toolkit、nvcc 和 C++17。运行前保存 `nvidia-smi`、`nvcc --version` 与提交号。

## Implementation

提交源提供 solve，校验启动结果并同步。本地测试器调用该入口验正，然后单独用同一个底层 launch 做事件和同步 host 计时。

入口为 [本地模型](examples/vector_add_model.py)、[CUDA 示例](examples/vector_add.cu) 和 [Colab Notebook](experiments/day08_colab.ipynb)。

## Correctness Verification

测试 N=0、1、127、128、129、1003。使用二进制可精确表示的小数，逐项与 CPU 相加对照，NaN 守卫应保持不变。若平台可用，保存 Test/Submit 的实际返回。

## Benchmark Methodology

N=1、128、1024、1048576。先采设备事件毫秒，再用 steady_clock 计单次 launch、错误检查和设备同步，重复 7 次取微秒中位数。两组都复用设备缓冲；均不包含分配、H2D/D2H 和 CPU 对拍。

共享计时器先预热 5 次并同步，再用 CUDA Events 收集 7 组样本，每组 10 次，取单次均摊毫秒的中位数。

## Raw Results

[记录表](benchmark_results.csv) 仅保留预填的配置或阶段。真实运行时从 Notebook 下载原始 CSV 与运行环境，避免把模型结果填进 GPU 字段。**GPU validation pending**。

## Analysis

对同一 N 先统一毫秒与微秒。一个是批次均摊的设备事件，另一个是主机观察的单次同步窗口，两者不能直接相减得出精确启动成本。

## Limitations

LeetGPU 判题、配额与 GPU 配置由平台决定。本地夹具刻意使用小范围可精确表示值，不能代替完整的浮点策略。

## Conclusion

本课 4 项 CPU 单元测试通过。真实 CUDA 编译、实机对拍与本课的设备观测仍为 Pending。

## Future Work

指定同一 GPU 分别测冷启动、热 launch、含传输的端到端时间；核验平台合法输入域与测试环境。
