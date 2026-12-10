# Day 44 · 单头注意力 · 为什么第一个 token 看不到第二个

想象一句话只有两个位置。第一个位置预测下一个 token 时，第二个位置还是未来信息。先写出第一个位置可以读取哪一行 V，再用两个小矩阵把注意力算一遍。

## 1. Knowledge Framework

能画出 `QKᵀ → scale → mask → softmax → 加权 V`，能辨认分数表的行列和 softmax 方向，并能用例子验证未来位置被屏蔽。[Day 43 的张量轴](../Day43/README.md) 是前置。

### 学习时间安排

| 环节 | 时间 | 产出 |
|---|---:|---|
| 手写两位例子 | 65 分钟 | 圈出第一个位置可看的键 |
| 上游公式与轴 | 70 分钟 | 弄清 Q、K、V 各自负责什么 |
| 读 PyTorch 文档 | 45 分钟 | 核对缩放及 mask |
| 运行与对拍 | 105 分钟 | 对照有 mask 与无 mask |
| 边界实验 | 75 分钟 | 检查输出形状和权重 |
| 验收 | 40 分钟 | 手算一行因果注意力 |

必做 400 分钟。选做 40 分钟，改变 V 但保持 Q 和 K。

## 2. Fundamentals

Q（query）发出查询，K（key）用于打分，V（value）提供最后加权的数据。Q 的第 i 行与 K 的第 j 行点积，放进 scores[i,j]。除以特征维度的平方根，再沿每行做 softmax，得到一个查询看各个键的权重。

```text
两位置的因果 mask   键 0    键 1
查询 0               可看    屏蔽
查询 1               可看    可看
```

被屏蔽的分数先填负无穷，softmax 得到 0。查询 0 的权重因此是 `[1,0]`。如果 V 的两行分别是 `[2,0]` 和 `[0,4]`，它的输出就是 `[2,0]`。查询 1 能混合两行。

## 3. Prerequisites

复习 [Day 25 的 softmax](../../05-Triton/Day25/README.md)。矩阵 `Q[T,D] @ Kᵀ[D,T]` 产生 T×T 的分数表。V 的最后一维可以是 Dv，最终输出为 T×Dv。

## 4. Source Code Analysis

参阅 [Attention Is All You Need](https://arxiv.org/abs/1706.03762) 的缩放点积和 [PyTorch SDPA](https://docs.pytorch.org/docs/2.15/generated/torch.nn.functional.scaled_dot_product_attention.html)。在 [attention_steps.py](examples/attention_steps.py) 中按顺序找到 scores、mask、weights、output，每一步都能在纸上写出一个形状。

## 5. Project Practice

用 [Day 43 的 PyTorch 环境](../Day43/README.md#5-project-practice) 或 [CPU Notebook](experiments/day44_colab.ipynb)。先找因果版首行权重，再看未屏蔽版同一行。

```bash
python -B 08-LLM-Systems/Day44/examples/attention_steps.py
python -B -m unittest discover -s 08-LLM-Systems/Day44/tests -v
```

若第一行没有取到第一个 V，先检查屏蔽的是分数表的哪个三角区域，再检查 softmax 的维度。

## 6. Experimental Research

固定输入 Q、K、V，只切换因果掩码。核对第一行、行权重和、实际输出以及 PyTorch SDPA 的结果。 [实验报告](experiment_report.md)

## 7. Research Extension

下一课为多个 head 独立计算注意力。每个 head 的分数表仍沿键轴归一化，只增加一条 head 轴。

## 8. Assessment

验收条件为三项 CPU 测试通过，八题答对六题，能给三个 token 画出因果 mask。先写理由，再展开答案。

1. 分数的第 i 行对应哪个位置？
2. 分数的第 j 列？
3. 缩放的分母？
4. softmax 沿哪一轴？
5. 因果模型中查询 0 能看哪些键？
6. 屏蔽位置的权重是什么？
7. V 有 5 维时输出最后一维？
8. 改变 V 会不会改变权重？

<details>
<summary>参考答案</summary>

1. 第 i 个查询。
2. 第 j 个键。
3. sqrt(D)。
4. 键轴。
5. 键 0。
6. 0。
7. 5。
8. 同一 Q 和 K 下权重保持，输出可变化。

</details>

[研究题](research_questions.md) · [上游资料](references.md)
