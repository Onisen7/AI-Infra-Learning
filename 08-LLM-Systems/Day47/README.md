# Day 47 · 小型 GPT 前向 · 每个位置怎样得到一个 loss

昨天用 `[a,b,c]` 配出目标 `[b,c,d]`。今天让模型在每个位置给词表里的 4 个字符打分。先预测输出需要多少个数，再跟着代码找到这些分数如何与目标对齐。

## 1. Knowledge Framework

能读懂 `[B,T,V]` logits 和 `[B,T]` 标签，能手算均匀预测的交叉熵并运行前向与反向。先确认 [Day 46 的错位标签](../Day46/README.md)。

### 学习时间安排

| 环节 | 时间 | 产出 |
|---|---:|---|
| 手排 logits | 60 分钟 | 给每个位置画四个候选 |
| 前向与 loss | 75 分钟 | 标出特征与词表轴 |
| 读 nanoGPT | 50 分钟 | 查 token/位置嵌入和交叉熵 |
| 本地运行 | 100 分钟 | 检查前向、mask 和梯度 |
| 错误对照 | 75 分钟 | 对拍长度与均匀分数 |
| 自测 | 40 分钟 | 用另一形状预测张量 |

必做 400 分钟。选做 40 分钟，研究只返回末位置 logits 的推理接口。

## 2. Fundamentals

```text
IDs [B,T] → token 嵌入 + 位置嵌入 → [B,T,C]
→ 因果注意力、残差和 MLP → 词表投影 [B,T,V]
→ 与目标逐位置比较 → 标量 loss
```

对于 B=1、T=3、V=4，模型给出 12 个分数。交叉熵读取每个位置对应目标的概率。如果 4 个 logits 都为 0，softmax 给每项 1/4，该位置的损失是 `-ln(1/4)=ln(4)`。训练时将 B 和 T 合并，每个位置仍保留整张词表。

## 3. Prerequisites

复习 [多头注意力](../Day45/README.md) 与 [训练目标](../Day46/README.md)。残差把层输入和层输出相加，因而要求两者形状一致。

## 4. Source Code Analysis

在 [nanoGPT 的 GPT.forward](https://github.com/karpathy/nanoGPT/blob/3adf61e154c3fe3fca428ad6bc3818b27a3b8291/model.py) 追踪 token/位置嵌入、词表投影及 `cross_entropy`。[tiny_gpt.py](examples/tiny_gpt.py) 独立实现一个 decoder block，通过固定例子检查每个位置的输出。

## 5. Project Practice

使用 [PyTorch CPU](../Day43/README.md#5-project-practice) 或 [CPU Notebook](experiments/day47_colab.ipynb)。先预测形状，再运行。

```bash
python -B 08-LLM-Systems/Day47/examples/tiny_gpt.py
python -B -m unittest discover -s 08-LLM-Systems/Day47/tests -v
```

均匀 logits 的手算结果用于测试。示例模型的初始化权重不同，打印出来的 loss 要以实际输出为准。

## 6. Experimental Research

先用均匀 logits 校验 loss，再改最后一个输入 token，检查前两个位置的输出是否保留，最后检查 loss 的反向梯度。 [实验报告](experiment_report.md)

## 7. Research Extension

下一课加入优化器，在同一固定训练集上多走几步，再用自回归方法逐项生成。评估时要给数据与功能范围限定。

## 8. Assessment

验收条件为三项测试通过，八题答对六题，能解释从输入 ID 到交叉熵经过的形状。先写理由，再展开答案。

1. B=2、T=3、V=4 的 logits 有几个数？
2. V 轴表示什么？
3. 全零 logits 的正确类概率是多少？
4. 四类均匀概率的交叉熵？
5. 标签占用词表轴吗？
6. 残差两边的形状？
7. 改最后一个 token 能影响第一个位置吗？
8. 为什么不能拿随机初始化的 loss 宣称已训练？

<details>
<summary>参考答案</summary>

1. 24。
2. 候选词表项。
3. 1/V。
4. ln(4)。
5. 每个位置只给一个目标 ID。
6. 两边一致。
7. 因果注意力下首位置看不到未来。
8. 权重尚未通过训练数据迭代变化。

</details>

[研究题](research_questions.md) · [上游资料](references.md)
