# Arithmetic Intensity（算术强度）

## 概念

选定数据流量边界后，用 FLOP 数除以该边界上的字节数。

## 学习用途

它能将算法或实现的访存代价与 Roofline 带宽上界联系起来。

## 例子与 CUDA 联系

`FP32 c[i]=a[i]+b[i] 的逻辑强度为 1/(4+4+4)=1/12 FLOP/B。`

Tiling、融合或 cache 复用可降低给定层级的字节量，提高该层的算术强度。

## 常见误区

逻辑字节量与实际 L2 或 DRAM 字节量不同。对比时使用同一层级和统计口径。

回到 [Day 1](../../01-GPU-Architecture/Day01/README.md) 或 [Day 2](../../01-GPU-Architecture/Day02/README.md)。
