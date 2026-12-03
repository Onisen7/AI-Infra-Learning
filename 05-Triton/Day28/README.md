# Day 28 · Triton-Puzzles 复盘与 CUDA 融合对照

把 Phase 4 的 mask、布局、归约、融合和候选评测放回一个可复现的跨实现实验。当前 **GPU validation pending**。

## 1. Knowledge Framework

能重跑本阶段 CPU 用例、将一个 Triton 融合实现对应到 CUDA C++、核对两条程序的验证和计时窗口，并写明性能结论适用的工作负载。

### 学习时间安排

| 环节 | 时间 | 产出 |
|---|---:|---|
| 阶段结构复盘 | 65 分钟 | 列出六课的关键信息 |
| 同口径与复现 | 75 分钟 | 标记跨实现对照条件 |
| 源码比较 | 55 分钟 | 对照 CUDA 与 Triton 索引 |
| GPU/CPU 验收实作 | 95 分钟 | 汇总真实 CSV 或待测 |
| 性能归因 | 80 分钟 | 分析启动、字节和资源 |
| 自测 | 35 分钟 | 提出可证伪的改进假设 |

必做 405 分钟（6 小时 45 分钟）。选做 40 分钟，捕获跨实现时间线。

## 2. Fundamentals

| 能力 | 证据 |
|---|---|
| [Day 22](../Day22/README.md) | Program ID、offset、mask 和 guard |
| [Day 23](../Day23/README.md) | 独立 row/col stride 与二维尾部 |
| [Day 24](../Day24/README.md) | 行内 reduction 与广播 |
| [Day 25](../Day25/README.md) | 计算精度和稳定 softmax |
| [Day 26](../Day26/README.md) | 三步与融合的数据流及计时 |
| [Day 27](../Day27/README.md) | 首次候选选择和稳态 CUDA events |

本课复用 Day 26 的 ReLU(0.5x+0.25)，加入一个 CUDA kernel。相同数据、算术、FP32 和验证逻辑下，比较各自已选启动参数。Triton 的 BLOCK=256 描述逻辑 program 数据块，CUDA 128 是物理线程块大小。测到的差别反映完整实现及参数选择。

## 3. Prerequisites

理解 [Triton mask](../Day22/README.md)、[CUDA 错误和同步](../../02-CUDA-Basics/Day09/README.md)、[GPU timing 窗口](../../04-Kernel-Optimization/Day15/experiment_report.md)。知道一次独立参考对拍与一次计时需要不同输出证据。

## 4. Source Code Analysis

对照 [Day 26 的 apply_elementwise](../Day26/examples/affine_relu.py) 与 [affine_relu_cuda.cu](examples/affine_relu_cuda.cu)。追踪 Triton tensor offsets 和 CUDA 整数 index 生成，找出二者的边界、连续地址与相同 arithmetic。与 [Triton Vector Addition](https://triton-lang.org/main/getting-started/tutorials/01-vector-add.html) 官方教程的 launch grid 对照。

## 5. Project Practice

用 [fusion_review.py](examples/fusion_review.py) 合并真实匹配 shape 的输出。先在同一台支持的 NVIDIA GPU 上依照 [Day 26](../Day26/README.md#5-project-practice) 生成 `fusion.csv`，并为 CUDA 编译以下独立示例。Colab 可分别使用 [Triton](../Day26/experiments/day26_colab.ipynb) 和 [CUDA Notebook](experiments/day28_colab.ipynb)，组合时要求使用同一 GPU 环境。

```bash
python -B -m unittest discover -s 05-Triton/Day28/tests -v
mkdir -p build/day28
nvcc -O3 -std=c++17 -lineinfo 05-Triton/Day28/examples/affine_relu_cuda.cu -o build/day28/affine_relu_cuda
./build/day28/affine_relu_cuda --check
./build/day28/affine_relu_cuda > build/day28/cuda-fusion.csv
python -B 05-Triton/Day28/examples/fusion_review.py build/day26/fusion.csv build/day28/cuda-fusion.csv
```

## 6. Experimental Research

记录小 N 与大 N 的 Triton 分离、Triton 融合、CUDA 融合三组时间、launch 次数与模型字节。[实验报告](experiment_report.md) 说明统一流程和可比范围。

## 7. Research Extension

若 Triton 与 CUDA 性能不同，优先对照相近的每 CTA 工作量，检查 device memory 指令、launch resource 与 profiler。下一阶段阅读 LLVM IR，追踪高级表达式怎样变成可优化的操作序列。

## 8. Assessment

验收条件为 Phase 4 的 CPU 测试通过，八题中能作答至少六题，并给出另一个形状的公平比较计划。GPU 实测单独记录。

1. 哪个检查能够发现尾部写入 padding？
2. 导致 Triton 与 CUDA 输出可以比较的条件有哪些？
3. BLOCK=256 与 128 threads 能直接当成同一参数吗？
4. 两种融合结果各执行几个 kernel？
5. 中间张量分配是否在这个设备计时窗口内？
6. 候选收益只有几微秒时怎样确认差异？
7. 日常报告的相对值依赖什么分母？
8. 怎样记录本实验还缺少的证据？

<details>
<summary>参考答案</summary>

1. 检查预置哨兵在 kernel 运行前后是否变化。
2. 使用相同算术、输入、精度、正确性约定和可复现硬件环境。
3. 各自的物理含义不同，需说明资源与逻辑分块。
4. 两者都是一次。
5. 预分配在事件前，计时只包住计算路径。
6. 进行多次独立重跑并保留调度和波动证据。
7. 选定比较方向，例如分离时间除以 Triton 融合时间。
8. 用 Pending 和缺失字段表示真实 CUDA 编译、设备时间和 profiler 状态。

</details>

完成 [研究题](research_questions.md) 和 [参考资料](references.md)。
