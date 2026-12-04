# Day 12 · 两段设备归约与 warp shuffle

本课把 Day 6 的主机收尾移到设备上。对照第二段用 shared tree 或 warp shuffle 的正确性及性能。当前 **GPU validation pending**。

## 1. Knowledge Framework

能解释 kernel 之间的同步边界、根据输入长度计算 partial 数、画出完整 warp 参与的 shuffle，并用 CPU 模型验证当 partial 多于 128 时没有漏项。前置为 [Day 6 的块内树](../../01-GPU-Architecture/Day06/README.md) 与 [Day 11 的线程映射](../Day11/README.md)。若上一课尚未完成，先复算最后一个不满块的有效线程。

### 学习时间安排

| 环节 | 时间 | 产出 |
|---|---:|---|
| 前置复习与推导 | 75 分钟 | 画一个尾块与第二段的工作分配 |
| 同步及 Warp 原理 | 60 分钟 | 标注 shuffle 与 barrier 的范围 |
| 上游源码 | 45 分钟 | 阅读 NVIDIA warp 汇总的写入顺序 |
| CPU 与 CUDA 实践 | 100 分钟 | 对拍 partial 数跨 128 的输入 |
| 实验与归纳 | 80 分钟 | 建立两段总耗时的对照 |
| 验收 | 40 分钟 | 自测和一项研究设计 |

必做 400 分钟（6 小时 40 分钟）。选做 40 分钟，单独分析后段或比较浮点误差。

## 2. Fundamentals

```text
N 项 → stage_one：每块 128 项 → P=ceil(N/128) 个 partial
      同一 stream 的 kernel 边界 → finish：一个块 → 设备标量
```

第二段的线程 t 从 t 开始，以 128 为步长遍历 partial 数组。N=16385 时 P=129，线程 0 会累加 partial[0] 和 partial[128]。第一段只需要块内树，第二段等待第一段结束由同一 stream 的控制顺序保证。

- shared 版放入 128 个共享槽，复用 Day 6 的树。
- shuffle 版每个 warp 用五轮 `__shfl_down_sync` 归约，lane 0 写出一个 warp total。块内 barrier 后，第一个 warp 读四个 total，其余 28 个 lane 用 0，并让全部 32 lane 参加第二次 shuffle。只有 lane 0 输出标量。

两个第二段末尾的加法顺序可能不同，小整数对拍不能证明一般 FP32 输入按位一致。

## 3. Prerequisites

复习 [Reduction 与浮点精度](../../knowledge-base/gpu/reduction-and-precision.md)、[Shared Memory 与 barrier](../../knowledge-base/gpu/shared-memory.md) 及 [Day 5 的 Warp 掩码](../../01-GPU-Architecture/Day05/README.md)。把“无输入时给 0”与“仍须参加集合指令”的条件分开。

## 4. Source Code Analysis

在 [NVIDIA reduction_kernel.cu](https://github.com/NVIDIA/cuda-samples/blob/aeab82ff306b12ae980f40109d9b0152f77b1f12/cpp/2_Concepts_and_Techniques/reduction/reduction_kernel.cu) 中找 `warpReduceSum`、warp leader 写共享数组和随后的块 barrier。官方不同变体的 mask 范围有自己的参与条件。本课 [CUDA 示例](examples/two_stage_reduce.cu) 固定完整 warp，在最后一次 shuffle 中把空槽显式置 0。

## 5. Project Practice

[本地模型](examples/two_stage_model.py) 验证分组、strided 归属和最终求和。设备实现需 NVIDIA GPU、nvcc 与 C++17，或打开 [Colab Notebook](experiments/day12_colab.ipynb)。

```bash
python -B 02-CUDA-Basics/Day12/examples/two_stage_model.py
python -B -m unittest discover -s 02-CUDA-Basics/Day12/tests -v
mkdir -p build/day12
nvcc -O3 -std=c++17 -lineinfo 02-CUDA-Basics/Day12/examples/two_stage_reduce.cu -o build/day12/two_stage_reduce
./build/day12/two_stage_reduce --check
./build/day12/two_stage_reduce > build/day12/day12-gpu.csv
```

## 6. Experimental Research

保持 stage_one、数据与启动形状一致，改变 finish kernel 的实现。默认样本测两次 launch 组成的完整设备链，不能从总耗时直接推出第二段的快慢。流程和计量口径见 [实验报告](experiment_report.md)。

## 7. Research Extension

如果输入大到让一个块成为收尾瓶颈，可递归运行多块归约再收束。比较这种调度方案与为求和使用并发原子更新时的吞吐与精度可重复性。

## 8. Assessment

验收条件为独立回答前六题至少五题、本地测试通过，并能解释第二段掩码。

1. N=129 时 stage_one 有几个 partial？
2. P=129 时谁负责最后一个 partial？
3. 第二段会去等待别的 block 的 shared memory 吗？
4. 128 线程对应几个 warp？
5. 第一个 warp 最终读几个 warp total？
6. 其余 lane 为何补 0 而不是退出？
7. 中间出现无同步的共享读写会怎样？
8. 设备时间是否包含 D2H？

<details>
<summary>参考答案</summary>

1. 2。
2. 线程 0，通过第二次 strided 迭代。
3. 第一段的 partial 写在 global memory，同一 stream 的 kernel 顺序提供阶段边界。
4. 4。
5. 4。
6. 它们位于完整参与掩码中，0 是加法单位元。
7. 共享数据可能在写入完成前被其他 warp 读取。
8. 两次 launch 一起计时，D2H 在窗口外。

</details>

用 [研究题](research_questions.md) 和 [参考资料](references.md) 检查你的实验解释。
