# Day 7 · GPU-Puzzles 小结实验报告

## Experiment Objective

在等价的 Map→Zip→ReLU→Reduce 算法上比较分离四个 kernel 与融合一个 kernel。

## Hypothesis

融合可避免 scratch 的逻辑全局访存并减少三个 launch。设备收益受缓存、寄存器和工作量影响。

## Hardware Environment

本地 Windows 用 CPU 验证教学模型。真实 NVIDIA GPU 型号、compute capability、驱动和时钟在 Colab 或其他 GPU 机器实测时记录。

## Software Environment

CPU 测试使用 Python 3.12 标准库，代码支持 Python 3.10+。GPU 路径使用 CUDA Toolkit、nvcc 和 C++17。运行前保存 `nvidia-smi`、`nvcc --version` 与提交号。

## Implementation

两版输入相同，分离版两个中间阶段按槽位原地更新 scratch，融合版直接在寄存器中计算逐项结果。两版复用共同的共享树。

入口为 [本地模型](examples/puzzle_model.py)、[CUDA 示例](examples/puzzle_pipeline.cu) 和 [Colab Notebook](experiments/day07_colab.ipynb)。

## Correctness Verification

用 CPU 对每个输出 partial 计算独立预期；GPU 每版写前填 NaN，按块逐项回传比较。用 N=1、65、128、129、1003 测端点与尾块。

## Benchmark Methodology

N=1003、1048576，B=128。每次测量单位为分离四个 launch 的整条链或融合一次 launch，均排除 H2D/D2H。可用 nsys profile --trace=cuda 观察 --check 的发起顺序，另用 ncu 的 MemoryWorkloadAnalysis_Tables 单测阶段。保留 profiler 与无 profiler 计时的独立证据。

共享计时器先预热 5 次并同步，再用 CUDA Events 收集 7 组样本，每组 10 次，取单次均摊毫秒的中位数。

## Raw Results

[记录表](benchmark_results.csv) 仅保留预填的配置或阶段。真实运行时从 Notebook 下载原始 CSV 与运行环境，避免把模型结果填进 GPU 字段。**GPU validation pending**。

## Analysis

分离版理论 32N+4P B，融合版 8N+4P B。先判断小 N 的固定开销，再用实际 L2/DRAM 计数解释大 N。CPU 示例产生 partial [21,8]。

## Limitations

两版本反复重用数据。事件按相同启动次序采样，时钟和热状态可能影响公平性。

## Conclusion

本课 4 项 CPU 单元测试通过。真实 CUDA 编译、实机对拍与本课的设备观测仍为 Pending。

## Future Work

分别反转测量次序和扫描规模。若有 profiler，报告某一层字节、寄存器占用和动态指令。
