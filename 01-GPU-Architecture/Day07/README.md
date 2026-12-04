# Day 7 · GPU-Puzzles 小结

课程与个人状态见 [进度](../../PROGRESS.md)。真实 CUDA 编译、运行验证与相关测量为 **GPU validation pending**。

## 1. Knowledge Framework

- 将 Map、Zip、ReLU 与 Reduction 组合成一个端到端小题。
- 能比较分离和融合的正确性、kernel 数与理论流量。
- 用可观察的证据完成 Phase 1 回顾，解释索引、同步、带宽和一个潜在瓶颈。

前置是 [Day 2 的 Map/Zip 示例](../Day02/gpu_puzzles/README.md) 与 [Day 6 的求和](../Day06/README.md)。先复查 N=129 的尾块和 partial，再写本课每个处理阶段的读写。

### 学习时间安排

| 环节 | 时间 | 产出 |
|---|---:|---|
| 前置复查 | 30 分钟 | 手算一个上一课的边界 |
| 原理 | 65 分钟 | 图解数据路径和控制条件 |
| 基础补齐 | 35 分钟 | 写出关键公式并核对单位 |
| 源码阅读 | 45 分钟 | 标记 upstream 与本课的职责 |
| 实践 | 85 分钟 | 综合 Map、Zip、ReLU 与归约，对照融合和分离版本 |
| 实验研究 | 65 分钟 | 写对照、结果记录和局限 |
| 拓展 | 30 分钟 | 提出可验证的改进 |
| 验收 | 40 分钟 | 完成自测与一个研究题方案 |

必做 395 分钟（6 小时 35 分钟）。选做约 45 分钟，复现实验报告中的拓展条件。

## 2. Fundamentals

定义 `y[i]=max((a[i]+10)+b[i],0)`，然后按块求和。分离版本四次 launch，先 Map，再 Zip（按位置原地加），再 ReLU（仍按位置原地），最后共享内存归约。每个阶段的相关 launch 在同一默认 stream，后续阶段看到先前阶段的输出。

```text
分离   A → Map → scratch → Zip(+B) → scratch → ReLU → scratch → Reduce → P 个 partial
融合   A,B → 每线程计算 ReLU → 每块共享树 → P 个 partial
```

给定 `a=[-15,-13,1,4,-22]`，`b=[2,3,-4,0,20]`，五个 y 分别为 `[0,0,7,14,8]`。B=4 时 partial 为 `[21,8]`。同一个输入槽只被同一个线程原地读写，和跨线程的 shared tree 是不同的依赖。

令 P=ceil(N/B)，每个 FP32 占 4 B。分别计 Map 8N B、Zip 12N B、ReLU 8N B、Reduce 4N+4P B，分离共 32N+4P B。融合的源代码逻辑路径为读 A/B 8N B、写 partial 4P B。缓存可能满足中间流量，必须另外查看实际 DRAM 计数。

## 3. Prerequisites

复查 [全局内存合并](../../knowledge-base/gpu/global-memory-coalescing.md)、[Shared Memory](../../knowledge-base/gpu/shared-memory.md) 和 [Reduction 与浮点精度](../../knowledge-base/gpu/reduction-and-precision.md)。本课把每线程独立的逐项阶段与需要块内同步的归约分开。

## 4. Source Code Analysis

在 [GPU-Puzzles 固定版本](https://github.com/srush/GPU-Puzzles/blob/0e2426b4e4b12e0ae109f7827c14bd0aa62502e2/README.md) 的 Map 与 Zip 题中阅读 `map_spec` 和 `zip_spec`。前者给每个元素加 10，后者逐项相加。再检查 Guard 练习对超出有效范围的线程提出的条件。本课的 [CUDA 综合题](examples/puzzle_pipeline.cu) 自主加入 ReLU 及归约，使用相同的 Day 6 块级辅助函数。

## 5. Project Practice

先跑两种 CPU 路径，再写 N=129 的两块索引。GPU 运行 `--check` 时逐项比较每个 partial，确认两版都匹配同一个 CPU oracle。

从仓库根运行 [本地模型](examples/puzzle_model.py) 和 [CUDA 示例](examples/puzzle_pipeline.cu)。CPU 需要 Python 3.10+，GPU 路径需要 NVIDIA GPU、nvcc 和 C++17，或使用 [Colab Notebook](experiments/day07_colab.ipynb)。

```bash
python -B 01-GPU-Architecture/Day07/examples/puzzle_model.py
python -B -m unittest discover -s 01-GPU-Architecture/Day07/tests -v
mkdir -p build/day07
nvcc -O3 -std=c++17 -lineinfo 01-GPU-Architecture/Day07/examples/puzzle_pipeline.cu -o build/day07/puzzle_pipeline
./build/day07/puzzle_pipeline --check
./build/day07/puzzle_pipeline > build/day07/day07-gpu.csv
```

先保存 GPU 型号、驱动与 nvcc 版本。若对拍报错，按最小失败尺寸重跑 `--check` 并核对本课边界。

## 6. Experimental Research

固定 FP32 数据、N、block size 及输出，比较分离四次 launch 与融合一次 launch。记录每种端到设备链的事件时间，另找一个可证伪的瓶颈解释。见 [实验报告](experiment_report.md)。

## 7. Research Extension

Phase 1 验收顺序为画出线程映射、解释两类同步、估出逻辑字节和运行边界测试。复看 [Day 3](../Day03/README.md) 的 sectors/req 和 [Day 5](../Day05/README.md) 的路径掩码。Phase 2 从 [Day 8](../../02-CUDA-Basics/Day08/README.md) 的独立调用合同开始。

## 8. Assessment

验收条件为前六题至少答对五题、本地 CPU 测试通过，并能写出一项可复现实验。GPU 运行条件具备时，再附实机日志与原始 CSV。

1. Map 的输出是什么？
2. ReLU 会改变哪些值？
3. 示例的两个 partial 是什么？
4. 为何 Zip 可原地写 scratch？
5. 为何分离版不用在 kernel 之间调用块 barrier？
6. 融合版线程读了什么？
7. 32N+4P 表示 DRAM 字节吗？
8. 如何证实少 launch 是主因？

<details>
<summary>参考答案</summary>

1. 每个输入加 10。
2. 负值置零。
3. 21、8。
4. 同一个线程读写同一个位置，各槽没有跨线程依赖。
5. 同一 stream 的 launch 自身按提交顺序执行。
6. 各读一个 A、一个 B，有效结果进入共享树。
7. 它是源码逻辑流量，实际 DRAM 取决于缓存与访存。
8. 扫 N 并用 trace 和内存指标排除其他支配项。

</details>

继续 [开放性研究题](research_questions.md)，需要查证时看 [上游资料](references.md)。
