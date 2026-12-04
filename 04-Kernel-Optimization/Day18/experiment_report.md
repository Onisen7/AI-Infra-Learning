# Day 18 · 地址模式与对齐实验

## 问题与假设

轻量算子可能受合并访问约束。偏移与 stride 会改变访问覆盖，向量化有机会减少一组元素的加载指令。以 GPU 实际测量验证规模和硬件影响。

## 环境

记录 GPU、compute capability、CUDA Toolkit、编译参数和 Git SHA。当前 **GPU validation pending**。

## 方法

1. 按 [主课命令](README.md#5-project-practice) 测 N=1、4、7、513，并检查前后与 stride 间隙中的 guard。
2. 各模式固定 N=1,048,579 和基础算术，保存相同验证口径。事件计时预热 5 次，取 7 组的中位，每组包含 10 次 kernel。逻辑 GB/s = 2×N×4 / (milliseconds×10⁶)。
3. 剖析时固定同一二进制、设备和输入，保存工具计数器的名称及定义。可用 `cuobjdump --dump-sass build/day18/alignment_access` 检查对应 kernel 的加载与写回。工具测量和普通运行分开。

## 证据和结论

[CSV 模板](results/benchmark-template.csv) 只列运行配置。对齐、stride 与组大小各用其合适对照。stride4 的分配占用明显更大，工作集及 cache 影响要在解释中一起考虑。已验证的 CPU sector 数是给定地址模型下的推导，真实物理事务和运行时间保留 Pending。
