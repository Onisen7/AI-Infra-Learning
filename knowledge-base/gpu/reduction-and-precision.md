# Reduction 与浮点精度

归约把一组数据合并成较少的值。加法的单位元是 0。块内树可把输入写入共享数组，先合并相距 B/2 的槽，再把步幅逐轮减半。每轮完成后同步，再读下一轮需要的结果。线程少于完整块时用单位元补槽。

一棵 B 槽的二叉树需要 B−1 次加法，深度 log₂B。各块分别写 partial；第二阶段可由 CPU 或另一个 GPU kernel 完成。普通块级同步无法覆盖全 grid。

FP32 加法的舍入与次序相关。`(1e8+1)-1e8` 按 FP32 每步舍入可能得到 0，而先合并正负大数可得到 1。做精度对照时保留输入排列、精度模式和高精度参考。近零结果优先采用可解释的绝对误差。

参见 [Day 6 实验](../../01-GPU-Architecture/Day06/experiment_report.md) 和 [NVIDIA Floating Point and IEEE 754](https://docs.nvidia.com/cuda/floating-point/index.html)。
