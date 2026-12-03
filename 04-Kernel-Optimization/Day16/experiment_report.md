# Day 16 · Shared Memory Tiling 实验

## 问题与假设

Tile 增大时完整 tile 步中每个输入元素的潜在复用提高，但性能还受纳入的共同加载、barrier、资源和边界影响。测量验证哪种配置表现更好。

## 环境

OS、GPU、驱动、nvcc、编译选项及 Git SHA 均待真实执行时填写。当前 **GPU validation pending**。

## 方法

1. 按 [实验命令](README.md#5-project-practice) 先做双方向尾块与 K 尾部的完整对拍。
2. 固定 (127,251,65) 与 (256,256,256) 两个 shape，比较 naive、Tile 8 与 Tile 16。复用 Day 15 的双精度参考和误差容限。
3. 预热 5 次、7 组计时，每组 10 次默认流计算，取单次中位设备时间。H2D/D2H 和验证在计时窗口外。
4. 记录每块 shared memory 的静态需求 2×T²×4 字节，理论请求与实际设备事务分别记录。

## 记录和结论

在 [CSV 模板](results/benchmark-template.csv) 记录实际值。比较 tiled_16 与 naive_16 等线程量条件，再比较 tile 8 与 tile 16。较大 tile 同时改变块大小及同步开销，测到的差值需结合这些因素解释。
