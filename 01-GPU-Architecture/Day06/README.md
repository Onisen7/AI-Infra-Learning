# Day 6 · Reduction 基础

课程与个人状态见 [进度](../../PROGRESS.md)。真实 CUDA 编译、运行验证与相关测量为 **GPU validation pending**。

## 1. Knowledge Framework

- 能手算共享内存树的配对、步幅与归约轮数。
- 能验证奇数输入和尾块，解释相邻 block 为什么各自产生一个 partial。
- 用 CPU FP32 模型比较串行加法、树形加法和高精度参考。

前置是 [Day 4 的块内同步](../Day04/README.md) 和 [Day 5 的活跃 lane](../Day05/README.md)。先确认所有线程参与 barrier 的条件，再画出一轮中哪些线程实际执行加法。

### 学习时间安排

| 环节 | 时间 | 产出 |
|---|---:|---|
| 前置复查 | 30 分钟 | 手算一个上一课的边界 |
| 原理 | 65 分钟 | 图解数据路径和控制条件 |
| 基础补齐 | 35 分钟 | 写出关键公式并核对单位 |
| 源码阅读 | 45 分钟 | 标记 upstream 与本课的职责 |
| 实践 | 85 分钟 | 手算 N=5、B=4，验证奇数输入与 FP32 加法次序 |
| 实验研究 | 65 分钟 | 写对照、结果记录和局限 |
| 拓展 | 30 分钟 | 提出可验证的改进 |
| 验收 | 40 分钟 | 完成自测与一个研究题方案 |

必做 395 分钟（6 小时 35 分钟）。选做约 45 分钟，复现实验报告中的拓展条件。

## 2. Fundamentals

Reduction（归约）把多个元素合并为更少的结果。本课做求和，加法的单位元为 0。对实数，树形合并与顺序求和具有相同数学含义；FP32 每一步舍入，使加法顺序影响数值结果。

给定 N=5、B=4、输入 `[3,-1,4,2,8]`，先把块 0 装成 `[3,-1,4,2]`，块 1 装成 `[8,0,0,0]`。块 0 在 stride=2 时写前两槽为 `[7,1]`，stride=1 时得到 8。块 1 归约后得到 8。每块 thread 0 写一个 partial，主机将两个 partial 加为 16。

```text
每线程加载或补 0 → barrier
stride=B/2 → 小于 stride 的线程读写对应对 → barrier
stride 减半，重复到 1 → thread 0 写 partial[block]
```

每轮同步保护下一轮的共享读取，即使某线程没有这一轮的加法也要参加。块内一棵树有 B−1 次加法、深度 log₂(B)。网格由多个独立块构成，完成全局归约还需处理 partial。

浮点反例 `[10^8,1,-10^8]`。每步舍入到 FP32 时，串行先算前两项会丢掉 1；用 B=4 的本课树先配第 0 和第 2 项，之后还能保留 1。一次反例只说明次序影响结果，准确性还取决于输入分布。

## 3. Prerequisites

读 [Reduction 与浮点精度](../../knowledge-base/gpu/reduction-and-precision.md) 与 [Shared Memory](../../knowledge-base/gpu/shared-memory.md)。区分 `ceil(N/B)` 的块数、B 个共享槽和最终只保留一个槽的语义。

## 4. Source Code Analysis

阅读 [NVIDIA reduction_kernel.cu](https://github.com/NVIDIA/cuda-samples/blob/aeab82ff306b12ae980f40109d9b0152f77b1f12/cpp/2_Concepts_and_Techniques/reduction/reduction_kernel.cu) 中的 `reduce2`，找出递减 stride、尾部补 0 和第 0 个线程的写回。本课固定 B=128，在 [block_sum.cuh](examples/block_sum.cuh) 放块内树；驱动在 [reduction.cu](examples/reduction.cu) 中对拍每个 partial，再用 double 在主机合并。

## 5. Project Practice

先用本地模型重现三项浮点反例，再改为 N=129 的小整数输入，检查两个块是否分别覆盖 128 和 1 项。真实 GPU 的 `--check` 会对拍所有 partial 和总和。

从仓库根运行 [本地模型](examples/reduction_model.py) 和 [CUDA 示例](examples/reduction.cu)。CPU 需要 Python 3.10+，GPU 路径需要 NVIDIA GPU、nvcc 和 C++17，或使用 [Colab Notebook](experiments/day06_colab.ipynb)。

```bash
python -B 01-GPU-Architecture/Day06/examples/reduction_model.py
python -B -m unittest discover -s 01-GPU-Architecture/Day06/tests -v
mkdir -p build/day06
nvcc -O3 -std=c++17 -lineinfo 01-GPU-Architecture/Day06/examples/reduction.cu -o build/day06/reduction
./build/day06/reduction --check
./build/day06/reduction > build/day06/day06-gpu.csv
```

先保存 GPU 型号、驱动与 nvcc 版本。若对拍报错，按最小失败尺寸重跑 `--check` 并核对本课边界。

## 6. Experimental Research

固定 block size，比较 N=1003 与 N=1048576 的 GPU partial kernel。另将高动态范围序列改变排列，在 CPU 模型中记录串行、块树相对 `math.fsum` 的绝对误差。见 [实验报告](experiment_report.md)。

## 7. Research Extension

后续可递归地把 partial 作为下一次 kernel 的输入，或用 CUB 做基准。优化前先把浮点容差、空输入语义、CPU 合并时间与设备计时边界写清楚。

## 8. Assessment

验收条件为前六题至少答对五题、本地 CPU 测试通过，并能写出一项可复现实验。GPU 运行条件具备时，再附实机日志与原始 CSV。

1. N=129、B=128 需要几个块？
2. 为什么尾部用 0？
3. B=128 时有几轮？
4. 谁写 partial？
5. 未参与某轮加法的线程可跳过 barrier 吗？
6. 五项手算例子的 partial 是什么？
7. 为什么要对拍每个 partial？
8. GPU event 结果含主机合并吗？

<details>
<summary>参考答案</summary>

1. 2。
2. 0 是加法单位元。
3. 7 轮，从 stride=64 到 1。
4. 每个块的 thread 0，写 partial[blockIdx.x]。
5. 不可在本实现跳过，所有块线程都参加。
6. 8 和 8，总和 16。
7. 错误可能相互抵消，仅比总和可能漏检。
8. 本课的结果只计 partial kernel。

</details>

继续 [开放性研究题](research_questions.md)，需要查证时看 [上游资料](references.md)。
