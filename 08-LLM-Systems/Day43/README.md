# Day 43 · PyTorch 张量 · 从 token ID 到三维输入

假如词表给「猫」编号 2，输入 `[[2,0],[1,2]]`。数字 2 并不会直接参加模型的矩阵运算。先用编号查表，找到它对应的向量，再看模型每一步增加或保留了哪一轴。

## 1. Knowledge Framework

能画出 `[B,T] → [B,T,C] → [B,T,O]`，会用一份手算输出核对 PyTorch，也能从 stride 看出转置视图的轴互换。[Day 42](../../07-MLIR-TVM/Day42/README.md) 的逐项形状检查仍适用。

### 学习时间安排

| 环节 | 时间 | 产出 |
|---|---:|---|
| 手画 token 表 | 60 分钟 | 查出第一个编号的向量 |
| 核对 shape 和 stride | 75 分钟 | 画三维轴和换轴 |
| 读 PyTorch 源码 | 45 分钟 | 确认 Embedding 的输入契约 |
| 运行与对拍 | 105 分钟 | 跟踪输出和无效形状 |
| 小实验 | 75 分钟 | 比较一个视图与连续副本 |
| 自测 | 40 分钟 | 按新 shape 独立推导 |

必做 400 分钟。选做 40 分钟，检查展开 view 时是否产生复制。

## 2. Fundamentals

```text
ids [B,T] → 查表 → embedded [B,T,C] → 线性投影 → logits [B,T,O]
B 批次，T 每条序列长度，C 特征数，O 每个位置的输出数
```

例子第一个编号是 2，取嵌入表第 2 行 `[2,1,0]`。投影两行分别是 `[1,0,1]` 和 `[0,1,1]`，做点积得到 `[2,1]`。其他位置照样处理。若要把时间轴提到前面，`transpose(0,1)` 改变坐标解释。`stride` 给出沿某轴走一步时，底层移动多少个元素。

## 3. Prerequisites

复习 [Day 10 的二维索引](../../02-CUDA-Basics/Day10/README.md) 和 [Day 23 的视图](../../05-Triton/Day23/README.md)。词表编号用整数，嵌入表和投影权重用浮点数。

## 4. Source Code Analysis

读 [PyTorch v2.15.0 的 Embedding](https://github.com/pytorch/pytorch/blob/v2.15.0/torch/nn/modules/sparse.py) 和 [Tensor Views](https://docs.pytorch.org/docs/2.15/tensor_view.html)。在 [token_tensor.py](examples/token_tensor.py) 对照查表前后的轴，再看 linear 如何替换最后的特征维。

## 5. Project Practice

安装 PyTorch CPU，或用 [CPU Notebook](experiments/day43_colab.ipynb)。先只核对第一个位置，再核对所有形状。

```bash
python -m pip install torch==2.15.0 --index-url https://download.pytorch.org/whl/cpu
python -B 08-LLM-Systems/Day43/examples/token_tensor.py
python -B -m unittest discover -s 08-LLM-Systems/Day43/tests -v
```

若报宽度不一致，核对嵌入向量长度是否等于投影权重的输入维度。

## 6. Experimental Research

固定原数据，交换 B、T 轴后检查 shape、stride 和对应坐标。用手工点积核对嵌入与投影数值。 [实验报告](experiment_report.md)

## 7. Research Extension

下一课将每个 token 向量投影出 Q、K、V，让不同位置之间产生依赖。先能写出查表与投影的输入输出轴，就能跟上后续矩阵乘法。

## 8. Assessment

验收条件为三项 CPU 测试通过，八题答对六题，能独立给 B=2、T=3、C=4 写出嵌入输出形状。先写理由，再展开答案。

1. B 和 T 各是什么？
2. 编号 2 查哪一行？
3. 7 行 4 列的嵌入表中，C 是多少？
4. 输入 [2,3] 查表后形状？
5. 线性投影改变哪一轴？
6. `transpose(0,1)` 交换什么？
7. stride 的单位是什么？
8. 为什么词表编号用 int64？

<details>
<summary>参考答案</summary>

1. 批次和序列长度。
2. 从 0 数的第 2 行。
3. 4。
4. [2,3,4]。
5. 最后的特征维。
6. 批次和时间。
7. 元素数。
8. 本课将它作为查表索引。

</details>

[研究题](research_questions.md) · [上游资料](references.md)
