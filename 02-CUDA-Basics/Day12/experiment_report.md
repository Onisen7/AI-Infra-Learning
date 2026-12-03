# Day 12 · 两段归约实验报告

## Experiment Objective

对照相同的设备第一阶段加 shared 收尾或 shuffle 收尾，覆盖 partial 超过 128 的实例。

## Hypothesis

shuffle 路径可能减少第二段的共享读写与块级同步。整条 GPU 链对这种差异的敏感性会受第一段所占时间影响。

## Hardware Environment

本地 Windows 上使用 CPU 模型。GPU 类型、驱动、频率和 compute capability 待实机记录。

## Software Environment

CPU 需要 Python 3.10+。设备端需要 CUDA Toolkit 与 C++17，保存 nvcc、驱动、GPU 和提交号。

## Implementation

[CUDA 实现](examples/two_stage_reduce.cu) 使用同一 stream 的两次 kernel。第二段一个块采用 128 个线程分担 partial，使用共享树或 warp shuffle。[CPU 模型](examples/two_stage_model.py) 只核对索引归属和整数和值。

## Correctness Verification

GPU 用例计划覆盖 N=1、127、128、129、1003、16385，与 CPU 参考比对。夹具由小整数构成，中间和可在 FP32 中精确表示。16385 产生 129 个 partial，足以检测只有每线程读一次的错误。

## Benchmark Methodology

N=1003 与 1048576，第一段使用 128 线程每块，第二段一个 128 线程块。测试完正确性后预热 5 次，采 7 组，每组套同样的两次 launch 共 10 轮，记录 CUDA Events 的单轮均摊中位数。拷贝和对拍在窗口外。若要归因第二段，另外用 profiler 观察两个 kernel 时间线。

## Raw Results

[实测表](benchmark_results.csv) 预填参数，实测字段留空。**GPU validation pending**。

## Analysis

保持两版 P 值一致，先核对正确性。比较整条链和分阶段耗时，结合动态指令与共享相关指标分析。不要仅凭全链时间推断第二段单独的速度。

## Limitations

只比对两种第二段组织方式。CPU 模型未执行 GPU shuffle 或屏障。浮点误差、硬件性能和实际线程调度需要 GPU 证据。

## Conclusion

GPU 编译、实机输出和计时均待验证。

## Future Work

比较不同输入规模下的一块收尾、设备多级树与 CUB，开展独立的精度和吞吐实验。
