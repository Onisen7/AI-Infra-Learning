# Occupancy（占用率）

## 概念

Occupancy 描述活跃或理论可驻留 warp 数相对于每 SM 的最大可驻留 warp 数。

## 学习用途

它可帮助推断 latency hiding 的机会，不能直接代表 GPU 利用率。

## 例子与 CUDA 联系

`假设 4 个 128 线程块可驻留，设备最多 64 warp/SM，则理论值为 4×4/64=25%。`

用 CUDA Occupancy API 计算资源上限，并结合实际 Achieved Occupancy、带宽和 scheduler 指标判断。

## 常见误区

每块 33 个线程需要 2 个 warp slot。短 grid、尾波和分歧可能影响实际表现。

回到 [Day 1](../../01-GPU-Architecture/Day01/README.md) 或 [Day 2](../../01-GPU-Architecture/Day02/README.md)。
