# Day 19 · Roofline 与 GPU Profiling

为 [Day 15](../Day15/README.md) 和 [Day 17](../Day17/README.md) 的 SGEMM 建立性能上限模型，再用同层流量和真实运行时间检验假设。当前 **GPU validation pending**。

## 1. Knowledge Framework

定义 FLOP、字节、算术强度、带宽上限、峰值算力和 ridge point。区分源代码模型、设备计数器及 profiler 报告，能给同一算子写出分别对应 DRAM 与 L2 的解释。

### 学习时间安排

| 环节 | 时间 | 产出 |
|---|---:|---|
| 符号与单位 | 65 分钟 | 推导两个 ceiling |
| 内存层次和实测范围 | 75 分钟 | 标注流量统计边界 |
| 原论文和工具资料 | 55 分钟 | 写出 operational intensity 定义 |
| Python 与 CUDA 练习 | 95 分钟 | 复算生成值与旧 benchmark |
| Profiling 实验 | 80 分钟 | 区分 L2、DRAM 与重复回放 |
| 验收 | 35 分钟 | 回答八题并解释一处差异 |

必做 405 分钟（6 小时 45 分钟）。选做 45 分钟，比较大小不同的工作集。

## 2. Fundamentals

令 F 为浮点操作数，B 为跨指定内存层的字节数，AI=F/B。给定峰值计算 P 和对应层的带宽 BW，Roofline 上限为 min(P, BW×AI)，分界点 P/BW 在横轴上。P 用 GFLOP/s、BW 用 GB/s 时，上限同样是 GFLOP/s。

假设 FP32 GEMM 每项 A 和 B 读一次，C 写一次，N=M=K=256，则 F=33,554,432，B=786,432，AI≈42.67 FLOP/byte。给定教学假设 P=10,000 GFLOP/s、BW=400 GB/s，分界点为 25 FLOP/byte。当缓存命中、重读、写分配或重复 kernel 改变实际流量时，应重新用相应内存层的字节数计算。

## 3. Prerequisites

先复习 [Day 15 的 2MNK 定义](../Day15/README.md) 与 [Day 18 的逻辑字节](../Day18/experiment_report.md)。记录GiB 与 GB 的转换时留意两种基数。以下所有速率使用 GB=10⁹ bytes。理解理论运算数和工具根据执行指令计数得到的运算量可能不同。

## 4. Source Code Analysis

在 [Berkeley 原始 Roofline 报告](https://www2.eecs.berkeley.edu/Pubs/TechRpts/2008/EECS-2008-134.html) 找 operational intensity 的内存边界。在 [Nsight Compute 的 Roofline 文档](https://docs.nvidia.com/nsight-compute/ProfilingGuide/index.html#roofline-charts) 对照横轴、斜边、平顶和 ridge point。阅读 [Day 17 的代码](../Day17/examples/register_tiled.cuh)，指出源代码的 B 读取复用发生在哪一层。

## 5. Project Practice

[Roofline 计算器](examples/roofline.py) 使用标准库，可以在无 GPU 的机器运行。以下峰值是教学输入。若真实记录了层级流量，传 `--traffic-bytes` 和 `--level dram` 或 `--level l2`，同时换成对应的带宽。可选计时 `--measured-ms` 必须来自同一 kernel 和参数的真实运行。

```bash
python -B 04-Kernel-Optimization/Day19/examples/roofline.py --m 256 --n 256 --k 256 --peak-gflops 10000 --bandwidth-gbs 400
python -B -m unittest discover -s 04-Kernel-Optimization/Day19/tests -v
```

真实 GPU 用 [Day 17 编译命令](../Day17/README.md#5-project-practice) 生成 benchmark。也可在 [Colab 练习](experiments/day19_colab.ipynb) 使用模拟输入复算，采集设备计数器需要支持该能力的运行环境。

## 6. Experimental Research

先跑普通事件计时，再按能力选择 profiler 采集 Roofline 和内存统计。保持相同 shape、模式、精度及硬件。单次计量的 FLOP 数和字节数要匹配，不能用一次 kernel 的 FLOP 除以多轮数据传输。[实验报告](experiment_report.md) 给出采集路径及核对项。

## 7. Research Extension

增加独立的 L2 上限与 DRAM 上限。若模型预测富余但实际低于两条 ceiling，考虑同步点、kernel 启动、指令调度和小规模占用率。用测得的分段指标检验候选解释。

## 8. Assessment

验收条件为 CPU 测试通过，能独立复算教学样例并答对至少六题。真实计数器缺失时留 Pending。

1. 算术强度的单位是什么？
2. K 增大时 2MNK 怎样变化？
3. ridge point 如何计算？
4. 哪两个上限取较小值？
5. 256³ 教学 GEMM 的理想字节跨过哪条假设边界？
6. 可以把 L2 字节乘 DRAM 带宽求 L2 上限吗？
7. kernel 时间从毫秒换成有效 GFLOP/s 的公式是什么？
8. 工具给出点远低于 Roofline 时，还应查什么？

<details>
<summary>参考答案</summary>

1. FLOP/byte。
2. 给定 M 和 N，与 K 成正比。
3. P/BW。
4. 计算峰值和带宽×算术强度。
5. 只假设 A/B 读一次和 C 写一次。若不指定实际观测层，它是理想模型。
6. 应使用同一内存层的两类数据。
7. F/(ms×10⁶)。
8. 检查层级、计算精度、资源、调度及小 kernel 开销，并验证输入和采样区间。

</details>

继续完成 [研究题](research_questions.md)，核对 [参考资料](references.md)。
