# Day 13 · CUDA Streams、异步传输与 Pinned Memory

将同一个逐元素变换分块送入 GPU，用四个条件区分主机内存类型与提交方式，结合时间线解释拷贝和计算能否重叠。当前 **GPU validation pending**。

## 1. Knowledge Framework

先分清 CPU 提交、设备执行和结果可读三个时刻，再设计双 stream、双缓冲的分块流水线。完成后能解释为什么相同 stream 的顺序保护缓冲区复用，以及为什么仅凭总耗时无法证明实际重叠。

### 学习时间安排

| 环节 | 时间 | 产出 |
|---|---:|---|
| 复习及时间线 | 75 分钟 | 标注 H2D、kernel、D2H 的依赖 |
| Stream 与主机内存 | 70 分钟 | 比较 pageable 与 pinned |
| 上游源码 | 50 分钟 | 追踪分块偏移和 stream 参数 |
| 本地及 CUDA 练习 | 100 分钟 | 验证尾块和缓冲区复用 |
| 测量和解释 | 80 分钟 | 四组对照和一份时间线 |
| 自测 | 35 分钟 | 完成验收及一项研究设计 |

必做 410 分钟（6 小时 50 分钟）。选做 30 分钟，用时间线查看不同拷贝方向的重叠。

## 2. Fundamentals

**Stream（流）** 是一个带顺序的任务队列。同一流中的数据依赖可由提交顺序表达。不同流可能并行，也可能受硬件、运行时行为和任务提交先后限制。

```text
Stream 0 / Device slot 0: H2D(0) → F(0) → D2H(0) → H2D(2) → F(2) → D2H(2)
Stream 1 / Device slot 1: H2D(1) → F(1) → D2H(1)
Host: 提交分块 → 等两条 stream 完成 → 读取输出
```

这张图表达依赖，横向位置未标时间。块 2 复用 slot 0 时，块 0 的 D2H 已在此 stream 中排在前面。每块写回主机输出的不同区间。**Pageable memory（可分页内存）** 由普通主机分配器提供。**Pinned memory（页锁定主机内存）** 的物理页面可以保持驻留，以支持 CUDA 的异步 CPU↔GPU 传输。用 pageable 指针调用 CUDA 异步拷贝接口时，运行时可能进行同步或暂存。

## 3. Prerequisites

复习 [Day 8 的向量加法](../Day08/README.md) 中的尾线程保护，和 [Day 12](../Day12/README.md) 中同一 stream 的两阶段顺序。H2D 指 host-to-device，D2H 指 device-to-host。用 N=513、chunk_size=256 计算三个主机区间及其字节数，最后一块只有一个 FP32 值。

## 4. Source Code Analysis

在 [NVIDIA simpleStreams.cu](https://github.com/NVIDIA/cuda-samples/blob/5443602d89ed99aede2e4b7bf329daddeadb320e/cpp/0_Introduction/simpleStreams/simpleStreams.cu) 追踪 `run_multi_stream` 中的 `cudaStreamCreateWithFlags`、分块偏移、launch 的第四个参数和两次 `cudaMemcpyAsync`。该示例用四条流处理等长块，每条流分别分配输入和输出缓冲区。本课用两个可复用的原地更新缓冲区支持尾块，并比较两种主机分配和两种提交方式。源码入口为 [stream_pipeline.cu](examples/stream_pipeline.cu)。

## 5. Project Practice

[CPU 模型](examples/stream_model.py) 按 N、chunk_size 和流数量生成 `(start, count, slot)`，逐流复用局部缓冲区并与逐元素 oracle 对拍。CUDA 版把 `device_[slot]` 交给该流的三步数据链，`offset` 指向主机范围，`count` 决定拷贝字节数和 kernel 尾线程保护。每次运行在读输出前等所有异步工作完成。GPU 步骤需要 NVIDIA GPU、nvcc 和 C++17，也可使用 [Colab](experiments/day13_colab.ipynb)。

```bash
python -B 02-CUDA-Basics/Day13/examples/stream_model.py
python -B -m unittest discover -s 02-CUDA-Basics/Day13/tests -v
mkdir -p build/day13
nvcc -O3 -std=c++17 -lineinfo 02-CUDA-Basics/Day13/examples/stream_pipeline.cu -o build/day13/stream_pipeline
./build/day13/stream_pipeline --check
./build/day13/stream_pipeline > build/day13/day13-gpu.csv
```

## 6. Experimental Research

用相同 N、分块和运算对比同步 pageable、同步 pinned、双流异步 pageable、双流异步 pinned。用 CPU steady clock 覆盖整条 H2D→kernel→D2H 链，以及等待异步完成。对照方案、混杂因素及 Nsight Systems 观察方法见 [实验报告](experiment_report.md)。

## 7. Research Extension

在更重的 kernel 上保持拷贝量固定，比对加入计算后哪些延迟仍可隐藏。还可增加单流 async pinned 作为控制组来区分双流与调用形式的影响，再用 events 表达跨流依赖。

## 8. Assessment

验收条件为 CPU 测试通过，独立答对至少六题，并能具体指出让 slot 0 安全复用的两条操作。

1. 对 N=513、chunk_size=256，第三块传输多少字节？
2. 第三块放在哪个设备缓冲区？
3. 第一块的哪一步结束后允许第三块覆盖缓冲区？
4. 两个流各自有序，是否意味着它们彼此有固定顺序？
5. CPU 在哪个边界后可以读异步 D2H 的输出？
6. Pageable 指针能传给 `cudaMemcpyAsync`，这意味着什么？
7. 为什么在 GPU 时间线看见两条流还不足以证明重叠？
8. 为什么先预热再测 7 次？

<details>
<summary>参考答案</summary>

1. 4 字节。
2. 放在 slot 0，与第一块复用。
3. 第一块的 D2H 完成后。它在同一流里排在第三块的 H2D 之前。
4. 默认没有这个顺序。需要跨流事件等待或其他同步关系来表达依赖。
5. 对应流的 D2H 完成后，本课通过流同步等待。
6. 调用可工作，主机阻塞及设备重叠仍取决于内存类型、实现和运行环境。
7. 要看相同时间区间内 copy 与 kernel 是否实际同时执行。
8. 减少初始化影响，观察重复运行的波动并以中位数汇总。

</details>

继续完成 [研究题](research_questions.md)，并用 [参考资料](references.md) 核对主机同步语义。
