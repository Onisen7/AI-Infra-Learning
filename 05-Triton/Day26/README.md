# Day 26 · Triton Operator Fusion

比较将乘法、偏置、ReLU 三段分开执行与合并进一个 kernel 的版本。两者使用相同 Triton grid 与边界，能分辨少启动和少物化中间张量带来的影响。当前 **GPU validation pending**。

## 1. Knowledge Framework

认识 operator fusion、materialization 和 launch overhead。先判断语义能否保持，再量化临时缓冲、理论读写、launch 次数与实际计时。

### 学习时间安排

| 环节 | 时间 | 产出 |
|---|---:|---|
| 数据流和依赖 | 70 分钟 | 列出临时张量 |
| 计量与数值 | 75 分钟 | 计算两个实现的请求字节 |
| 上游资料 | 50 分钟 | 区分手写与图编译融合 |
| 代码和对拍 | 95 分钟 | 验证 ReLU 阈值与尾部 |
| 性能实验 | 80 分钟 | 比较数据量及启动次数 |
| 验收 | 35 分钟 | 完成自测和归因练习 |

必做 405 分钟（6 小时 45 分钟）。选做 45 分钟，验证实现的设备时间线。

## 2. Fundamentals

运算为 ReLU(0.5×x+0.25)。分离方案读写三个数组阶段，每项有 3 次读和 3 次写。融合仍执行相同逐元素数学，临时标量可保留在 program 内，每项仅读 x 和写 y。FP32 下的逻辑请求量为 24N 和 8N 字节，cache 可能降低实际 DRAM 字节。

```text
Separate: X → scale → Tmp1 → bias → Tmp2 → ReLU → Out
Fused:    X → [ scale → bias → ReLU ] → Out
```

数学等价需核对数值规则。FMA 可能合并乘加产生不同舍入。本课固定可精确表示的输入和系数，并相同 dtype；对于一般浮点数据应测试容差。

## 3. Prerequisites

复习 [Day 22 的逐元素 mask](../Day22/README.md)、[Day 25 的顺序和精度](../Day25/README.md) 与 [Day 19 的带宽口径](../../04-Kernel-Optimization/Day19/README.md)。从 N=257，BLOCK=256 推导两个 program 和第二个 program 唯一有效位置。

## 4. Source Code Analysis

阅读 [PyTorch Performance Tuning Guide](https://docs.pytorch.org/tutorials/recipes/recipes/tuning_guide.html#fuse-operations) 并与 [Triton Fused Softmax](https://triton-lang.org/main/getting-started/tutorials/02-fused-softmax.html) 对照数据流。本课 [apply_elementwise](examples/affine_relu.py) 将每个算子特化为独立 kernel，也让同一个编译路径构造合并版本。

## 5. Project Practice

[CPU 模型](examples/fusion_model.py) 验证输出、阈值和读写公式。真实运行使用 [Day 22 的 GPU 环境](../Day22/README.md#5-project-practice) 或 [Colab](experiments/day26_colab.ipynb)，PyTorch 仅作输出参考。两条 Triton 路径都检查尾部 guard。

```bash
python -B 05-Triton/Day26/examples/fusion_model.py
python -B -m unittest discover -s 05-Triton/Day26/tests -v
mkdir -p build/day26
python -B 05-Triton/Day26/examples/affine_relu.py --check
python -B 05-Triton/Day26/examples/affine_relu.py > build/day26/fusion.csv
```

## 6. Experimental Research

固定 BLOCK、算术、输入与输出，每种大小比较三次 launch 和一次 launch 的端到端 GPU 工作链时间。[实验报告](experiment_report.md) 给出 24N、8N 字节估算及时间线检查。

## 7. Research Extension

融合会增加 kernel 活跃临时量，跨元素依赖也可能限制可融合性。若两个后续算子都消费中间值，需要在保存、重算和扩大融合范围之间设计对照。

## 8. Assessment

验收条件为三个 CPU 测试通过，独立答对六题以上并能指出两个中间张量。

1. 分离路径提交几个 kernel？
2. 融合后需要物化哪些数组？
3. FP32 逻辑请求字节相差几倍？
4. 为什么 DRAM 事务不一定成同样比例？
5. 输入 x=-0.5 时输出是多少？
6. 如何让浮点 FMA 的差别可解释？
7. 这两版本计时是否含中间缓冲分配？
8. 中间值被两个路径使用时会改变什么？

<details>
<summary>参考答案</summary>

1. 三个。
2. 逻辑上只需要输入、输出；分离版另需 Tmp1、Tmp2。
3. 24N/8N=3 倍。
4. 数据可能在 cache，粒度、复用与字节层定义也有差别。
5. 0。
6. 先选择可精确表示的控制样例，再用真实输入和容差验证舍入差别。
7. 分配在预热和事件区间外。
8. 复用会影响中间张量物化的价值，可能选择重算或扩融合。

</details>

使用 [研究题](research_questions.md) 与 [参考资料](references.md)。
