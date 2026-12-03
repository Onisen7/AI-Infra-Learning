# Day 4 · 块内交换、正确性与访存对照

## Experiment Objective

用朴素和 tiled 两种方式计算一维三点 stencil，核对块内同步、halo 及末块正确性，再比较同规模下两种 kernel 的性能。

## Hypothesis

tiled 版在源码层降低对同一个全局输入的重复读取。较大的工作集可能受益，小规模数据可能因缓存、barrier 和额外的共享访存而收益有限。对 32 个活跃 lane 的标量列读取，模型预测 pitch=32 时有 32 路 bank 冲突，pitch=33 时每 bank 一个字。后者是独立的转置布局对照，不能用本 stencil 的时间代替验证。

## Hardware Environment

CPU 路径使用本地 Windows。GPU 型号、compute capability、L2 容量、驱动和时钟待记录。GPU 实验可用 Colab 或其他 NVIDIA GPU 环境。

## Software Environment

CPU 模型可用 Python 3.10+。编译使用 CUDA Toolkit、nvcc 与 C++17。记录 `nvidia-smi`、`nvcc --version` 和当前提交。CSV 包含设备名、compute capability、CUDA driver/runtime API 版本和采样参数。可选的 Compute Sanitizer 和 Nsight Compute 需要运行环境提供相应工具和权限。

## Implementation

[CPU 模型](examples/shared_memory_model.py) 串行执行块内写入和读取两阶段，并提供标量 bank 模型。[CUDA 代码](examples/shared_stencil.cu) 在同一组 FP32 输入上运行朴素与 tiled 两个 kernel。tiled 使用动态 shared memory，当 B=128 时恰用 520 B。所有线程初始化中心槽并参加 barrier，有效线程才写输出。[Colab Notebook](experiments/day04_colab.ipynb) 包含编译、边界测试和测量。

## Correctness Verification

GPU 每个版本先把输出初始化成 NaN，启动一次并同步，回传后逐元素与 CPU 三项和比较。测试整数值可在 FP32 中精确表示。N=1、127、128、129、257 涵盖两端、刚好整块和多个部分块。若有 Compute Sanitizer，从已构建仓库根运行：

```bash
for tool in memcheck racecheck synccheck; do
  compute-sanitizer --tool "$tool" --error-exitcode 1 ./build/day04/shared_stencil 129 tiled --check || exit 1
done
```

Memcheck 检查越界等内存错误，Racecheck 检查共享内存访问危险，Synccheck 检查同步原语的用法。单个实际 GPU 用例只证明该次执行的验证范围。CPU 测试可检查逻辑映射和 padding 模型，不能检查 GPU 的真实同步与访存。

## Benchmark Methodology

- 固定 N=2²²、B=128、FP32、输入与输出范围。正确性校验和缓冲分配、拷贝均在计时之外。
- 每个版本预热 5 次后同步。同一默认 stream 中用 CUDA Events 测 10 次 launch，除以 10，重复 11 轮取中位数。事件批次可能仍受调度与缓存影响。
- 两版统一用 `8N / (median_ms × 10⁶)` 计算有效逻辑 GB/s。分子是一份输入加一份输出的字节量，用于比较同一个算法的产出速度。用 profiler 收集 DRAM 字节数以估计实际外部存储流量。
- 默认依次运行两个版本。比较小 N 与较大 N 时分别记录 GPU 频率、缓存和运行顺序。可用 `naive`、`tiled` 模式在独立进程复测，再交换两者测量顺序以减少热状态影响。
- 可选运行 `ncu --section MemoryWorkloadAnalysis_Tables --launch-count 1 ./build/day04/shared_stencil 4194304 tiled --check`，跑一次 tiled 的正确性执行，查看全局及共享内存表。对朴素版本把模式改成 `naive`。Profiler 采样与普通 CUDA Events 计时分别记录。

## Raw Results

[结果表](benchmark_results.csv) 预填 N、版本和 block 配置，计时、设备和验证字段留空。**GPU validation pending**。CPU 地址模型输出单独记录，不填入 GPU 结果表。

## Analysis

朴素版有 `3N−2` 次逻辑全局读取，tiled 版有 `N+2(T−1)` 次，T 是实际块数。两版各写入 N 次。该推导对两端补零且 N≥1 成立。实机时先比较吞吐与时间，再看 DRAM 流量变化是否支持提出的解释。若不同，检查是否有缓存复用、同步负担或额外共享指令。对 padding 实验，分别比较同一指令的 shared load 行为和总体时间。

## Limitations

tiled 使用一次块内同步，本实验没有复用跨迭代缓冲。编译器可以重排或改变实际指令数。逻辑读取数不能直接换算 DRAM 流量，理论 bank 模型也不是 GPU 实测。GPU 环境可能不开放 profiler 计数器。

## Conclusion

归档时在 Windows（Python 3.12）运行 8 项 CPU 单元测试，全部通过，覆盖 stencil 边界、部分块、独立参考对拍，以及 bank 冲突与广播模型。CUDA 编译、实机对拍、Compute Sanitizer 与事件计时均待验证。

## Future Work

在保持输出语义的情况下比较几种 block size。将 CPU bank 模型和实际转置测量关联，分析 padding 对 shared load wavefront 数的影响。对于循环 stencil，再验证复用共享 tile 的同步方案。
