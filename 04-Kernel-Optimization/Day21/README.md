# Day 21 · SGEMM 与 LeetCUDA 阶段复盘

用相同输入口径回看朴素、共享分块、寄存器分块和参数搜索，并根据证据选择下一项优化。当前 **GPU validation pending**。

## 1. Knowledge Framework

能复现至少一个正确的基线和一个候选，说明何时观察到加速或变慢，并把实际性能变化联系到 profiler 或代码结构。阶段报告包含 shape、版本、timing boundary、独立参考、原始文件及下一项假设。

### 学习时间安排

| 环节 | 时间 | 产出 |
|---|---:|---|
| 阶段知识图 | 65 分钟 | 列出各方法改变的因素 |
| 复现与实验假设 | 75 分钟 | 写明基线、候选与可比条件 |
| LeetCUDA 源码 | 55 分钟 | 对比朴素与 K 分块 |
| CPU/GPU 复盘 | 95 分钟 | 生成可追溯的对照报告 |
| 性能归因 | 80 分钟 | 用指标提出下一项优化 |
| 验收 | 40 分钟 | 独立完成答题和研究设计 |

必做 410 分钟（6 小时 50 分钟）。选做 45 分钟，扩展到未覆盖形状。

## 2. Fundamentals

| 阶段 | 改动 | 应观察什么 |
|---|---|---|
| [Day 15](../Day15/README.md) | 单线程一项输出 | 设备基准、参考误差 |
| [Day 16](../Day16/README.md) | 共享 tile | 输入复用、barrier、尾部 |
| [Day 17](../Day17/README.md) | 每线程多项输出 | 寄存器数、spill |
| [Day 18](../Day18/README.md) | 地址布局与向量化 | sector 和对齐 |
| [Day 19](../Day19/README.md) | Roofline | 层级流量和算力 |
| [Day 20](../Day20/README.md) | 参数搜索 | 逐形状胜出配置与次优差距 |

相同形状下，加速比定义为 baseline_ms / candidate_ms。数值小于 1 表示该候选较慢。适用条件必须包含 shape、GPU、精度、布局和编译参数。性能差距接近波动时，单次排序只能作为复测线索。

## 3. Prerequisites

复习 2MNK、FMA、行主序、cooperative load 和 register pressure。不同行为对应不同证据。源代码能解释读写路径，编译器能报告静态资源，设备指标能描述实际执行。用有效 FLOP 与计时单位复算一次你的吞吐。

## 4. Source Code Analysis

在 [LeetCUDA 的 sgemm.cu](https://github.com/xlite-dev/LeetCUDA/blob/ee05341345c09d2029dc75d1de8a48310ae33595/kernels/sgemm/sgemm.cu) 对比 `sgemm_naive_f32_kernel` 的单项 dot product 与 `sgemm_sliced_k_f32_kernel` 的 A/B tile、加载坐标和同步。注意后者这段实现的直接输入装载依赖 shape 约束。课程 [tiled kernel](../Day16/examples/sgemm_tiled.cuh) 有自己的零填充以覆盖尾部，分别验证这两个实现接受的输入。

## 5. Project Practice

[阶段报告工具](examples/stage_review.py) 用 Day 15 的 `naive` 和 Day 20 的完整搜索 CSV，连接重合的两个 shape。两个 CSV 应来自同一 repo 版本、设备、精度和计时环境。默认只生成比较表。按前课命令先完成运行，可以用 [Colab](experiments/day21_colab.ipynb) 加载真实输出或单独执行 CPU 测试。

```bash
python -B -m unittest discover -s 04-Kernel-Optimization/Day21/tests -v
mkdir -p build/day21
python -B 04-Kernel-Optimization/Day21/examples/stage_review.py build/day15/sgemm-naive.csv build/day20/sgemm-search.csv > build/day21/review.csv
```

## 6. Experimental Research

先在 127×251×65 和 256×256×256 中选一个形状作深入分析，报告误差、baseline 与 candidate 的时间、次优差距及重复波动。再决定测 DRAM、shared memory、寄存器还是调度。[实验报告](experiment_report.md) 定义流程和证据格式。

## 7. Research Extension

如 profiler 支持，可增加编译资源与 device stall 原因。对判断不确定的候选做定向对照，记录原解释和反证。下一阶段把同一正确性、benchmark 和实验假设迁移到 Triton。

## 8. Assessment

验收条件为 CPU 工具测试通过，八题答对至少六题，并写出一条有数据支撑的改进假设。GPU 验收与测量仍可独立记为 Pending。

1. 什么情况下 speedup 小于 1？
2. 为什么只连接同样的 M/N/K？
3. 最快候选与次优接近时怎么处理？
4. Day 16 的零填充保护哪三个逻辑轴？
5. 如何区分编译器寄存器证据和运行中的瓶颈？
6. Day 18 的逻辑 GB/s 能直接作为实测 DRAM GB/s 吗？
7. 要跨设备复现至少需保留什么？
8. 如何把怀疑的内存瓶颈变成可证伪的假设？

<details>
<summary>参考答案</summary>

1. 当前候选的中位时间大于基线。
2. 形状同时改变精确工作量、tile 形状效率和可并行块数。
3. 保留两者原始数据，交叉重复以确认排序稳定性。
4. M、N 和 K。
5. ptxas 给资源和 spill 编译信息。性能因果还要对照设备采样与相关实验。
6. GB/s 分子定义不同，需用真实硬件字节及同一时间段计算。
7. 版本、输入、布局、精度、编译、GPU 型号、驱动和运行证据。
8. 指定内存层、可观察计数器、预期变化及保持不变的其他条件。

</details>

完成 [研究题](research_questions.md) 并核对 [参考资料](references.md)。
