# Day 48 · 训练和生成 · 让小模型续写 abcd

从 `ab` 开始，按 `abcdabcd…` 的规则下两项该是 `c` 和 `d`。今天让小模型先记住这段规律，再用自己的前一步输出作为下一步输入。

## 1. Knowledge Framework

能解释训练更新与推理生成的各自步骤，能重现实验并区分数据记忆与泛化。使用 [Day 47 的小模型](../Day47/README.md) 和 [Day 46 的训练批](../Day46/README.md)。

### 学习时间安排

| 环节 | 时间 | 产出 |
|---|---:|---|
| 手模拟两次生成 | 60 分钟 | 写出 ab→abc→abcd |
| 训练更新原理 | 75 分钟 | 标出前向、梯度和参数更新 |
| 读 nanoGPT | 45 分钟 | 追踪训练与 generate |
| 执行 CPU 实验 | 105 分钟 | 查看训练前后 loss 和续写 |
| 对照实验 | 75 分钟 | 比较步数及数据适用性 |
| 自测 | 40 分钟 | 解释训练和推理差别 |

必做 400 分钟。选做 45 分钟，换训练串并设计独立验证。

## 2. Fundamentals

```text
训练    给完整输入和目标 → 计算 loss → backward → optimizer.step
生成    给 ab → 取最后位置的 logits 选 c → 以 abc 继续选 d
```

训练有预先准备的下一项标签。推理逐步扩展输入，每一步只从最后位置选一个 token。这里使用贪心选择（argmax）。短序列超过 8 个 token 时，只看最近 8 个，并从窗口起点重新计算位置。本课训练串是重复的四字符，适合检验流程。

## 3. Prerequisites

复习 [交叉熵和梯度](../Day47/README.md)。训练每步清除旧梯度，新的反向结果供优化器更新。推理用 `inference_mode` 避免为生成建立梯度图。

## 4. Source Code Analysis

读 [nanoGPT train.py](https://github.com/karpathy/nanoGPT/blob/3adf61e154c3fe3fca428ad6bc3818b27a3b8291/train.py) 中的梯度与优化器更新，再看 [model.py](https://github.com/karpathy/nanoGPT/blob/3adf61e154c3fe3fca428ad6bc3818b27a3b8291/model.py) 的 `generate` 循环。本课 [train_and_generate.py](examples/train_and_generate.py) 用独立短文本、固定起点和贪心策略。

## 5. Project Practice

在 [PyTorch CPU](../Day43/README.md#5-project-practice) 或 [CPU Notebook](experiments/day48_colab.ipynb) 运行。先预测输出，再比较初始化和训练后的 loss。

```bash
python -B 08-LLM-Systems/Day48/examples/train_and_generate.py --steps 40
python -B -m unittest discover -s 08-LLM-Systems/Day48/tests -v
```

检查输出是否从 `ab` 延伸成 `abcdabcd`。训练用同一批样本，loss 结果用于观察是否学会这一小段规律。

## 6. Experimental Research

固定语料、初始种子和模型，只改变训练步数。对比同训练集 loss、固定提示的生成和不同上下文下的表现。 [实验报告](experiment_report.md)

## 7. Research Extension

生成始终重算最近的前缀，便于教学。下一课缓存已经得到的 K/V，比较每步只处理一个新位置的输出与整段重算。

## 8. Assessment

验收条件为三项 CPU 测试通过，八题独立答对六题，能手画一次训练更新与两步生成。先写理由，再展开答案。

1. 训练用哪个步骤更新参数？
2. 清旧梯度的作用？
3. 为什么只取最后位置的 logits？
4. 贪心策略怎样选词？
5. `inference_mode` 帮助什么？
6. 第一个预测字符来自哪里？
7. 这里降低的是哪种 loss？
8. 训练串续写正确能证明什么？

<details>
<summary>参考答案</summary>

1. optimizer.step。
2. 避免当前步无意累积之前的梯度。
3. 它预测当前前缀之后的一个 token。
4. 取最大 logit 对应 ID。
5. 避免生成时建立梯度图。
6. 从整个输入提示的最后位置得到。
7. 固定训练批上的 loss。
8. 流程学到玩具语料的规律；泛化要另用独立数据验证。

</details>

[研究题](research_questions.md) · [上游资料](references.md)
