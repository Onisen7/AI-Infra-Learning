# Day 46 · nanoGPT 数据入门 · 标签为什么右移一位

给模型看 `a b c`，我们希望它分别预测 `b c d`。今天先把这两行配好，再送给下一课的小模型计算 loss。

## 1. Knowledge Framework

能把字符映射为确定的整数编号，能手工切出输入与目标，能证明长度为 T 的窗口还要读取第 T+1 个 token。先确认 [Day 43 的输入轴](../Day43/README.md) 和 [Day 44 的可见范围](../Day44/README.md)。

### 学习时间安排

| 环节 | 时间 | 产出 |
|---|---:|---|
| 手切两条样本 | 60 分钟 | 验算相邻目标 |
| 词表与边界 | 70 分钟 | 写出最右侧合法起点 |
| 读 nanoGPT | 50 分钟 | 对照生成 batch 的索引 |
| 运行和换样本 | 100 分钟 | 输出两行 x/y |
| 实验 | 75 分钟 | 检查随机采样与确定对拍 |
| 自测 | 40 分钟 | 判断一条错位训练数据 |

必做 395 分钟。选做 40 分钟，比较按字符与按字节编码的长度。

## 2. Fundamentals

```text
文本索引      0   1   2   3
字符          a   b   c   d
输入 x        a   b   c
训练目标 y    b   c   d
```

`x[0]` 对应的任务是预测紧随其后的 `b`。目标 y 的三项统统来自原文本下一位置。构造一条长度 3 的训练样本，需要取一段长度 4 的文本。batch 只是在第一轴堆叠多条切片。

## 3. Prerequisites

理解 [Day 43 的 ID](../Day43/README.md)。从 0 编号，Python 切片不含右端。今天只用自写的短文本和字符词表。

## 4. Source Code Analysis

在 [nanoGPT prepare.py](https://github.com/karpathy/nanoGPT/blob/3adf61e154c3fe3fca428ad6bc3818b27a3b8291/data/shakespeare_char/prepare.py) 找字符映射，在 [train.py](https://github.com/karpathy/nanoGPT/blob/3adf61e154c3fe3fca428ad6bc3818b27a3b8291/train.py) 的 `get_batch` 查相差一位的两条切片。[char_batch.py](examples/char_batch.py) 用固定起点重现可手算规则。

## 5. Project Practice

使用 [PyTorch CPU](../Day43/README.md#5-project-practice) 或 [CPU Notebook](experiments/day46_colab.ipynb)。第一条样本 x 是 `[0,1,2]`，y 是 `[1,2,3]`。

```bash
python -B 08-LLM-Systems/Day46/examples/char_batch.py
python -B -m unittest discover -s 08-LLM-Systems/Day46/tests -v
```

若最后一个目标少一项，检查起点加 context 是否仍小于总长度。用最后一个合法起点复核。

## 6. Experimental Research

固定文本，改变起点与窗口宽度。检查第一条、最后一条和缺目标的错误情况。词表编码与解码应可往返。 [实验报告](experiment_report.md)

## 7. Research Extension

实际训练/验证应先切分原始数据，再从各自分区采样，避免近乎相同的重叠窗口跨分区。下一课把 `[B,T]` 标签与词表 logits 对齐。

## 8. Assessment

验收条件为三项测试通过、八题答对六题，并能独立对 N=8、T=3 给出最大合法起点。先写理由，再展开答案。

1. 长度 3 的样本实际需要几项文本？
2. y 相对 x 向哪边取？
3. N=8、T=3 的最大起点？
4. batch=[2,3] 的两个数是什么？
5. 字符怎么变为稳定 ID？
6. 为什么拒绝负 token ID 的解码？
7. 能否用相同窗口作为训练集与验证集？
8. 模型在位置 i 学的是哪个标签？

<details>
<summary>参考答案</summary>

1. 4。
2. 对应原文本的下一位置。
3. 4。
4. 样本数 2，每条 3 个输入 token。
5. 固定字符表的顺序。
6. 避免 Python 负下标回绕到表尾。
7. 应先独立划分数据再切窗口。
8. 源文本中 i 后面的 token。

</details>

[研究题](research_questions.md) · [上游资料](references.md)
