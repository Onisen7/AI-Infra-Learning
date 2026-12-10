# Day 45 · 多头注意力 · 哪个维度属于 head

一个 token 的 4 个特征要分给两个 head。先把 `[10,11,20,21]` 分成 `[10,11]` 和 `[20,21]`，再想这两份分别怎样沿同一序列做注意力。

## 1. Knowledge Framework

能把 `[B,T,C]` 变成 `[B,H,T,D]` 再还原，能说明分数表为什么是 `[B,H,T,T]`，并与 [Day 44 的单头参考](../Day44/README.md) 对拍。

### 学习时间安排

| 环节 | 时间 | 产出 |
|---|---:|---|
| 手分一个向量 | 60 分钟 | 明确 C=H×D |
| 换轴及因果关系 | 75 分钟 | 追踪 B、H、T、D |
| 读 nanoGPT 源码 | 50 分钟 | 找到 q、k、v 的 view 和 transpose |
| 运行和对拍 | 100 分钟 | 逐 batch、逐 head 验证 |
| 错误实验 | 75 分钟 | 解释不能整除的维度 |
| 验收 | 40 分钟 | 给新形状写出各层轴 |

必做 400 分钟。选做 40 分钟，画出加入输出投影的位置。

## 2. Fundamentals

```text
Q [B,T,C] → reshape [B,T,H,D] → transpose [B,H,T,D]
逐 head 的 QKᵀ 得到 [B,H,T,T]
加权 V [B,H,T,D] → transpose + reshape → [B,T,C]
```

如果 B=2、T=3、C=4、H=2，每个 head 的宽度 D=2。同一 batch 的两个 head 各有一张 3×3 分数表，批次之间没有注意力连接。合并时先把 T 轴放回 H 前面，再把相邻 H 和 D 合成 C。

## 3. Prerequisites

复习 [Day 43 的换轴](../Day43/README.md) 与 [Day 44 的矩阵形状](../Day44/README.md)。`reshape` 要保持总元素数。`transpose` 调整坐标轴的顺序。

## 4. Source Code Analysis

在 [nanoGPT model.py](https://github.com/karpathy/nanoGPT/blob/3adf61e154c3fe3fca428ad6bc3818b27a3b8291/model.py) 的 `CausalSelfAttention` 查找 q、k、v 先拆成几份，再用 `view` 与 `transpose` 选轴。本课 [multi_head.py](examples/multi_head.py) 直接输入已投影的 Q、K、V，便于聚焦形状和每个 head 的执行。

## 5. Project Practice

用 [PyTorch CPU](../Day43/README.md#5-project-practice) 或 [CPU Notebook](experiments/day45_colab.ipynb)。命令依次打印 2×3×4、2×2×3×2、每个 head 的 3×3 分数表形状，以及合并后的 2×3×4。

```bash
python -B 08-LLM-Systems/Day45/examples/multi_head.py
python -B -m unittest discover -s 08-LLM-Systems/Day45/tests -v
```

若发现两个 token 的结果混在一起，先写出 transpose 后哪一轴是 T，再检查是先还原轴还是直接 reshape。

## 6. Experimental Research

固定 Q、K、V，对照每个 head 单独计算的结果与 PyTorch 批量 SDPA，并核对 H 不能整除 C 时的提示。 [实验报告](experiment_report.md)

## 7. Research Extension

进入训练之前，先能说明每个位置的输出长度、它能读取的 key 范围和是否需要 padding。后续用这些输出预测词表中的下一个 token。

## 8. Assessment

验收条件为三项 CPU 测试通过，八题答对六题，能独立写出 B=2、T=5、C=12、H=3 的各层形状。先写理由，再展开答案。

1. C=12、H=3，D 是多少？
2. 哪个轴表示不同样本？
3. 拆头后 T 轴在哪？
4. B=2、H=3、T=5 的分数形状？
5. 合并 head 前先做什么？
6. H 整除 C 为何重要？
7. 一条序列的 token 会读另一条序列吗？
8. 本课如何验证输出？

<details>
<summary>参考答案</summary>

1. 4。
2. B。
3. [B,H,T,D] 的第 2 轴。
4. [2,3,5,5]。
5. 换回 [B,T,H,D]。
6. 每个 head 使用相等整数宽度。
7. 每个 batch 独立计算。
8. 用逐 batch、逐 head 的单头结果作为独立参考。

</details>

[研究题](research_questions.md) · [上游资料](references.md)
