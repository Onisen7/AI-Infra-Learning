# Cache（缓存）

## 概念

Cache 保留近期或临近的数据，通常按 cache line 或 sector 获取，命中可减少访问下层存储。

## 学习用途

重复读数据、相邻访问和缓存容量会影响 benchmark 的实际流量。

## 例子与 CUDA 联系

`依序读 32 个连续 FP32 值会访问 128 B 的连续区域，实际 cache/内存事务取决于硬件和对齐。`

按形状扫描可帮助区分缓冲区能放入 L2 与必须更多依赖 DRAM 的情况。

## 常见误区

Shared memory 由程序显式用来复用数据。Cache 自动管理，cache line 大小与架构相关。

回到 [Day 1](../../01-GPU-Architecture/Day01/README.md) 或 [Day 2](../../01-GPU-Architecture/Day02/README.md)。
