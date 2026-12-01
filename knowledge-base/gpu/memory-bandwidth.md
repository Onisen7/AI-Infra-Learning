# Memory Bandwidth（内存带宽）

## 概念

带宽表示单位时间移动的数据量，可按总线理论峰值、逻辑有效字节或硬件计数定义。

## 学习用途

性能分析需要注明测量层级、传输方向和单位。

## 例子与 CUDA 联系

`以 12N 字节和 t 毫秒计算 Vector Add 的逻辑有效带宽，公式为 12N/(t×10^6) GB/s。`

合并访问减少事务浪费，缓存命中可减少 DRAM 流量。用事件和 profiler 结合判断。

## 常见误区

GB/s 用 10^9，GiB/s 用 2^30。逻辑带宽可以因数据复用看起来超过 DRAM 规格带宽。

回到 [Day 1](../../01-GPU-Architecture/Day01/README.md) 或 [Day 2](../../01-GPU-Architecture/Day02/README.md)。
