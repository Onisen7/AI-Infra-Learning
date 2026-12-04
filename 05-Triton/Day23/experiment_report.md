# Day 23 · 布局对逐元素算子的影响

## 问题与假设

逻辑相同的两个矩形张量可能有不同的物理数据布局。改变 X 的 stride 可能影响设备访问事务。当前 **GPU validation pending**。

## 方法

先用 [主课命令](README.md#5-project-practice) 验证 1×1、1×35、9×1、9×35。记录真实 NVIDIA GPU、driver、PyTorch、Triton、CUDA 与 Git SHA。固定 Y 连续、输出为 padding 视图、tile 8×32。按 (33,257) 和 (257,1025) 各运行 X contiguous、transposed、padded。每种先逐元素对拍和哨兵检查，预热 5 次，再用 CUDA events 测 7 组×10 次运行，计算中位数。输入构造与任何布局复制在窗口外。

## 结果

[CSV 模板](results/benchmark-template.csv) 只给 shape 和 strides。如需判断事务差距，记录访存层级和真实 counters，并与普通设备计时区别。实际 GPU 时间留空。
