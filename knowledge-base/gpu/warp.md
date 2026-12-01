# Warp 与 Lane

## 概念

NVIDIA CUDA 将一个块的线程按线性顺序每 32 个分成一个 warp。Lane 表示线程在该 warp 中的位置。

## 学习用途

分支和访存通常需要从 warp 视角分析。

## 例子与 CUDA 联系

`一维 B=33 时，thread 0–31 属于 warp 0，thread 32 属于 warp 1、lane 0。`

跨块时重新分组。编译器可以根据 lane 访问关系选择连续布局和掩码。

## 常见误区

全局下标 / 32 不是通用 warp ID。多维块先按 x 变化最快的顺序线性化。

回到 [Day 1](../../01-GPU-Architecture/Day01/README.md) 或 [Day 2](../../01-GPU-Architecture/Day02/README.md)。
