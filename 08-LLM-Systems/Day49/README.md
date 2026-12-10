# Day 49 · 训练与推理复盘 · KV Cache 留下了什么

前缀从 `a b c` 变成 `a b c d` 时，前三个位置的 K、V 已经算过。今天把它们留下，只显式投影新 token，并和整段重算的输出核对。

## 1. Knowledge Framework

能区分 prefill 与 decode，能画出缓存 `[B,H,T,D]`，能根据 dtype 和形状计算字节数。先回顾 [Day 45 的 head 轴](../Day45/README.md) 和 [Day 48 的逐步生成](../Day48/README.md)。

### 学习时间安排

| 环节 | 时间 | 产出 |
|---|---:|---|
| 画缓存变化 | 60 分钟 | 从 T=3 追踪到 T=4 |
| 因果与缓存形状 | 75 分钟 | 说明新查询看到哪些键 |
| 上游资料 | 50 分钟 | 读缓存和对齐约束 |
| 本机对拍 | 105 分钟 | 覆盖两组并行批和多步 |
| 实验分析 | 75 分钟 | 手算真实 payload 字节 |
| 阶段验收 | 40 分钟 | 解释上下文溢出和临时复制 |

必做 405 分钟。选做 45 分钟，观察一次连续数组拼接的额外成本。

## 2. Fundamentals

```text
prefill    输入 a b c → 三处 K/V → 存下三项
decode     输入 d → 只算 d 的 Q/K/V → K/V 加入缓存
查询 d     对 a b c d 四项做注意力
```

本例一层、B=1、H=2、T=3、D=4。K 和 V 各有 24 个 f32 值，两份合计 `2×24×4=192` 字节。每加入一个位置，再增加 `2×1×2×4×4=64` 个有效字节。生成一步时当前查询位于最新位置，缓存只含可见的前缀和自己，所以不用重新套用方形训练 mask。

## 3. Prerequisites

复习 [Day 44 的因果三角](../Day44/README.md)。训练对完整序列计算多个查询，单 token decode 只产生一个查询。两条路径比较同一模型和同一前缀位置。

## 4. Source Code Analysis

[Hugging Face · Cache explanation](https://huggingface.co/docs/transformers/main/cache_explanation) 解释预填和缓存。对照 [kv_cache.py](examples/kv_cache.py) 的 `prefill` 和 `decode`，看哪两份值沿时间轴拼接，哪个输入按旧缓存长度设置位置偏移。

## 5. Project Practice

使用 [PyTorch CPU](../Day43/README.md#5-project-practice) 或 [CPU Notebook](experiments/day49_colab.ipynb)。默认例子缓存字节显示 192、256、320。每次输出和完整前缀重算核对。

```bash
python -B 08-LLM-Systems/Day49/examples/kv_cache.py
python -B -m unittest discover -s 08-LLM-Systems/Day49/tests -v
```

若第一步相同、第二步不同，先核对新位置偏移，再看拼接使用的轴和键的可见范围。

## 6. Experimental Research

固定同一权重，对比每步 cached 与 full-prefix 的最后一项 logits。用 B=2 覆盖批次，另测超过最大上下文时的行为。 [实验报告](experiment_report.md)

## 7. Research Extension

训练不会直接反复调用这个单步缓存接口。这份实现用 cat 便于看清语义，每步可能复制旧缓存。服务中的分块 KV 想解决动态扩容、共享与空间管理。

## 8. Assessment

验收条件为三项 CPU 测试通过，八题答对六题，能独立推导 T=3 时 192 字节的计算式。先写理由，再展开答案。

1. 缓存的是哪两个张量？
2. 唯一新增的查询属于哪个位置？
3. 时间轴是哪一维？
4. 本例 T=3、D=4 的 payload？
5. 为何还要设置位置偏移？
6. 为何单查询可见全部缓存键？
7. torch.cat 会有什么额外成本？
8. 怎样知道缓存输出正确？

<details>
<summary>参考答案</summary>

1. K 和 V。
2. 最后加入的 token。
3. [B,H,T,D] 的第 2 轴。
4. 192 字节。
5. 新 token 的嵌入需对应原序列位置。
6. 缓存只含已发生位置和当前 token。
7. 可能为新缓冲区复制旧数据。
8. 与相同前缀整段重算的末位置 logits 逐步对拍。

</details>

[研究题](research_questions.md) · [上游资料](references.md)
