# Day 24 · Triton Row Reduction 与 Broadcast

用 masked reduction 计算每行均值，再把标量广播给有效列，完成逐行去均值（row centering）。当前 **GPU validation pending**。

## 1. Knowledge Framework

能选择加法单位元、确定 reduction axis、计算有效分母并把结果广播回原行。比较 PyTorch 的两步实现和 Triton 的单个 kernel，并理解长行需要不同策略。

### 学习时间安排

| 环节 | 时间 | 产出 |
|---|---:|---|
| Row reduction | 70 分钟 | 从行向量推导标量均值 |
| 广播与尾部分析 | 75 分钟 | 写出单位元、分母和写回 mask |
| 开源源码 | 50 分钟 | 追踪归约轴 |
| CPU/GPU 练习 | 100 分钟 | 验证长度及输出 guard |
| 实验 | 75 分钟 | 比较两种宽度和基线 |
| 验收 | 35 分钟 | 完成八题与研究讨论 |

必做 405 分钟（6 小时 45 分钟）。选做 35 分钟，设计长行两段归约。

## 2. Fundamentals

一个 program 对应一行。令 W 是实际列数，BLOCK 是覆盖行的二次幂。未访问的位置通过 `other=0` 设为加法单位元，`tl.sum(values, axis=0)` 对逻辑列向量求和。均值分母是 W。标量均值与列向量相减，写回时仍按 W 检查。

```text
输入 [1,4,7], W=3, BLOCK=4
加载 [1,4,7,0] → sum=12 → mean=12/3=4
广播并相减 [-3,0,3,-4] → mask 写回 [-3,0,3]
```

换成 max 或乘法时需要选择对应单位元。归约顺序会影响非精确浮点数据，测试应声明精度和容差。

## 3. Prerequisites

复习 [Day 12 的两段归约](../../02-CUDA-Basics/Day12/README.md) 与 [Day 23 的 stride](../Day23/README.md)。分别识别 number of rows、row stride、实际宽度 W 和编译期 BLOCK。实现使用列 stride 为 1 的数据，允许输出有更宽的行距。

## 4. Source Code Analysis

在 [Triton-Puzzles Puzzle 7](https://github.com/gpu-mode/Triton-Puzzles/blob/4d794abed02292081500ebf4b1e35cd5fc5fb019/Triton-Puzzles.ipynb) 关注 Long Sum 如何处理大幅长度。在 [Fused Softmax](https://triton-lang.org/main/getting-started/tutorials/02-fused-softmax.html) 看单行归约和标量广播。本课 [center_rows](examples/row_center.py) 独立实现行均值与回减。

## 5. Project Practice

用 [CPU 模型](examples/row_model.py) 复算尾部、常量行、负值和单元素边界。GPU 路径跟 PyTorch FP64 均值参考对拍 FP32 输出，再检查物理 padding。用 [Day 22 环境](../Day22/README.md#5-project-practice) 或 [Colab](experiments/day24_colab.ipynb)。

```bash
python -B 05-Triton/Day24/examples/row_model.py
python -B -m unittest discover -s 05-Triton/Day24/tests -v
mkdir -p build/day24
python -B 05-Triton/Day24/examples/row_center.py --check
python -B 05-Triton/Day24/examples/row_center.py > build/day24/row-center.csv
```

## 6. Experimental Research

固定 1024 行，对照 W=65 与 513。比较相同输入、数值与输出 stride，观察 padding 比例和两个 PyTorch launch 的影响。[实验报告](experiment_report.md) 定义计时与环境。

## 7. Research Extension

当一个 program 容纳整行代价很高，可按 K 区间计算 partial sum，随后单独汇总并广播。下一课将同一 mask 路径用于稳定 softmax 的 max、exp 和 sum。

## 8. Assessment

验收条件为 CPU 测试通过，手算一个非整块行，并在八题中至少答对六题。

1. 一个 program 对应一行时 grid 大小是多少？
2. W=65 对应的最小二次幂 BLOCK 是多少？
3. 加法的无效 lane 填什么？
4. 均值分母为什么用 W？
5. 上例为什么不写回 -4？
6. 如果归约换成 max，0 总是安全的填充值吗？
7. 一个长行可怎样分成多个 program？
8. PyTorch 对照为什么有两个算子？

<details>
<summary>参考答案</summary>

1. 行数。
2. 128。
3. 0。
4. 只有 W 个逻辑元素参加均值。
5. 最后一个位置超出 W，store mask 关闭。
6. 对全负输入 0 会改变 max，使用负无穷等适当单位元。
7. 分段求部分和，随后汇总每行 partial，再广播。
8. 先计算均值，再从每个元素减去对应行均值。

</details>

完成 [研究题](research_questions.md)，结合 [参考资料](references.md) 分析更长的归约。
