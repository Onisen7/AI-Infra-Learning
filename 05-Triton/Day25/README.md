# Day 25 · 数值稳定的 Triton Softmax

对有限 logits 做按行 softmax。把减最大值、指数以及归约保留在一个 program 内，与 PyTorch FP64 参考对拍，再比较 FP32、FP16 输出。当前 **GPU validation pending**。

## 1. Knowledge Framework

能解释减最大值的代数关系、mask 中负无穷的作用、FP32 计算和较低精度存储的区别。能设计覆盖极大数值和尾部的输入。

### 学习时间安排

| 环节 | 时间 | 产出 |
|---|---:|---|
| 指数与归一化 | 70 分钟 | 手推稳定等式 |
| Mask 与数据类型 | 75 分钟 | 分析长行和 FP16 |
| 官方源码 | 55 分钟 | 找到 max、exp、sum 及写回 |
| 练习 | 95 分钟 | 使用参考结果与输出 guard |
| 测量分析 | 75 分钟 | 保存两种 dtype 的运行证据 |
| 验收 | 35 分钟 | 完成八题及扩展问题 |

必做 405 分钟（6 小时 45 分钟）。选做 45 分钟，比较 BF16 或更长行。

## 2. Fundamentals

Softmax 的第 i 项为 exp(xᵢ)/Σexp(xⱼ)。对分子和分母同时乘 exp(-m) 可得 exp(xᵢ-m)/Σexp(xⱼ-m)，一般令 m=max(x)。有限且非空输入中所有指数的自变量 ≤0，至少一个为 0，使分母至少是 1。非常小的概率仍可舍入为 0。

对 W=3、BLOCK=4 及 logits=[1000,1001,999]，无效位置填 -∞。减最大值后为 [-1,0,-2,-∞]，其指数为 [e⁻¹,1,e⁻²,0]。最后 mask 保护输出。GPU 路径输入有限且每行覆盖 N>0 项，精度转换后也需保持有限值。

## 3. Prerequisites

回顾 [Day 24 的单位元和广播](../Day24/README.md) 与 [Day 23 的 row stride](../Day23/README.md)。区分 logits 的存储精度、减法/指数和归约时的计算精度，以及概率写回精度。

## 4. Source Code Analysis

在 [Triton Fused Softmax](https://triton-lang.org/main/getting-started/tutorials/02-fused-softmax.html) 追踪 masked load、减 max、exp、sum 和 store。在本课 [softmax_rows.py](examples/softmax_rows.py) 比较同样的数学链。本课每个 program 只处理一行，官方示例在 program 内可按 stride 循环处理多行。

## 5. Project Practice

运行 [CPU 模型](examples/softmax_model.py) 复算大值、负偏移与统一行。真实 CUDA 使用 [Day 22 环境](../Day22/README.md#5-project-practice) 或 [Colab](experiments/day25_colab.ipynb)。Python 用 PyTorch float64 softmax 参考，再转到目标 dtype，与 Triton 输出逐项比较。

```bash
python -B 05-Triton/Day25/examples/softmax_model.py
python -B -m unittest discover -s 05-Triton/Day25/tests -v
mkdir -p build/day25
python -B 05-Triton/Day25/examples/softmax_rows.py --check
python -B 05-Triton/Day25/examples/softmax_rows.py > build/day25/softmax.csv
```

## 6. Experimental Research

测试 W=1 到 2049 的尾块，并在 256 行的 W=513 与 2049 上计时。比较 FP32 和 FP16 的精度与设备时间。[实验报告](experiment_report.md) 给出误差阈值、输入构造和独立对照细节。

## 7. Research Extension

超长行的多阶段 softmax 可先处理各 segment 的 max 和局部归一化和，再把 partial 结果调整到全局 max。进一步引入 online softmax，在 attention 分块中保留已有行级状态并更新。

## 8. Assessment

验收条件为四项 CPU 测试通过、八题至少六题答对，能手推 padding 对 exp 的贡献。

1. 减去任意同一常数为何不会改变精确 softmax？
2. 为什么选择最大值作为平移量？
3. masked load 的 `other=-inf` 有什么用途？
4. 在这里 exp(-∞) 等于多少？
5. W=2049 的最小二次幂 BLOCK 是多少？
6. FP16 输入为何先转 FP32？
7. 何时真实输出的行和可能略偏离 1？
8. 为什么还要检查输出 guard？

<details>
<summary>参考答案</summary>

1. 分子和分母消去一个公共因子。
2. 让指数的输入全不大于 0，且分母至少包含一项 1。
3. 不增加行最大值，也不会给指数分母增加额外贡献。
4. 0。
5. 4096。
6. 让指数、差和累计使用更高的工作精度。
7. 浮点计算和写回 dtype 的舍入都可能造成误差。
8. 验证写入 mask，防止物理 padding 被覆盖。

</details>

完成 [研究题](research_questions.md) 并参考 [原始资料](references.md)。
