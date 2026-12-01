# Roofline Model

## 概念

将性能上界表示为 P ≤ min(P_peak, BW × AI)。两条线在 P_peak/BW 相交。

## 学习用途

用一个模型判断某类优化会提高带宽端还是算力端的上界。

## 例子与 CUDA 联系

`假设 BW=500 GB/s、P_peak=20 TFLOPS，转折点为 40 FLOP/B，1/12 FLOP/B 的带宽上界约为 41.7 GFLOPS。`

在不改变流量边界时，融合或数据复用可能让点向高强度移动。理论常数随设备、数据类型和内存层级变化。

## 常见误区

这里的数据是教学假设。上界不是预测耗时，启动、并行度、指令效率和访问方式仍有影响。

回到 [Day 1](../../01-GPU-Architecture/Day01/README.md) 或 [Day 2](../../01-GPU-Architecture/Day02/README.md)。
