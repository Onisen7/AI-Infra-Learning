# Day 50 · vLLM PagedAttention · 一条请求的 KV 放在哪

如果每个缓存块能装 4 个 token，请求 A 先占了块 0。此时请求 B 占了块 1 和 2。A 再长一截，它还可以把下一段放在哪？今天用几张小表看分块 KV 的空间管理。

## 1. Knowledge Framework

能从逻辑 token 下标推算物理块和块内位置，能说明非连续物理块如何组成一条逻辑序列，并计算尾块空位。前置是 [Day 49 的 KV 字节统计](../../08-LLM-Systems/Day49/README.md)。

### 学习时间安排

| 环节 | 时间 | 产出 |
|---|---:|---|
| 手算请求块表 | 60 分钟 | 画出 A 和 B 的物理块 |
| 容量和尾部 | 75 分钟 | 区分有效 token 和未用槽位 |
| 阅读 PagedAttention | 45 分钟 | 找到逻辑块映射 |
| 运行 CPU 模型 | 105 分钟 | 验证扩容和回收 |
| 容量实验 | 75 分钟 | 改变块大小和请求长度 |
| 自测 | 40 分钟 | 追踪一个非连续下标 |

必做 400 分钟。选做 40 分钟，估算多层模型的缓存预算。

## 2. Fundamentals

```text
每块 4 个 token
A 的逻辑块 0 → 物理块 0
A 的逻辑块 1 → 物理块 3
A 的 token 4 → 逻辑块 1 的槽 0 → 物理块 3 的槽 0
```

表里的连续性属于逻辑下标。查找时，对位置做除法和取余，先得到逻辑块与槽位，再查该请求的块表。A 有 5 项占 2 块，留 3 个槽未用。B 也有 5 项，同样留 3 个。请求结束后回收整块，可再给新请求使用。

## 3. Prerequisites

复习 [Day 49 的缓存形状](../../08-LLM-Systems/Day49/README.md)。这里每块的单位是 token 槽位，乘以每个 token 的 K/V 有效字节才会得到内存字节的模型估算。

## 4. Source Code Analysis

读 [PagedAttention 原始论文](https://arxiv.org/abs/2309.06180) 的 blocks 与请求块表。[block_pool.py](examples/block_pool.py) 在 CPU 模拟分配和查表，用于验证索引与预算。论文及 vLLM 的共享、调度和 GPU 算子属于更完整的实现。

## 5. Project Practice

运行 [CPU Notebook](experiments/day50_colab.ipynb) 或下面的无依赖示例。先在纸上给 A 的 token 4 标位置，再比对输出中的 `(3,0)`。

```bash
python -B 09-AI-Infra/Day50/examples/block_pool.py
python -B -m unittest discover -s 09-AI-Infra/Day50/tests -v
```

假设只有两个空闲块，再举一个需要三块的请求。看分配失败后原状态应怎样保留。

## 6. Experimental Research

对照独占预留最大长度与按需分块，控制同一组实际请求长度。记录空槽、回收后的可用量及资源耗尽时是否发生部分分配。 [实验报告](experiment_report.md)

## 7. Research Extension

有相同前缀的请求可在更完整的系统共享缓存块。实际服务还要考虑请求退出后的引用关系，以及块的填充与被淘汰时机。

## 8. Assessment

验收条件为三项 CPU 模型测试通过，八题答对六题，并能手算一个动态扩容的请求。先写理由，再展开答案。

1. 逻辑块号怎样拿到？
2. 块内槽位？
3. A 的 token 4 在哪里？
4. 5 项和块大小 4，要几块？
5. 两条 5 项请求共多少未用槽？
6. 释放什么粒度的资源？
7. 空间不足时本模型如何处理？
8. 空槽如何换算字节？

<details>
<summary>参考答案</summary>

1. token 位置除以每块容量后向下取整。
2. 取余。
3. 物理块 3 的槽 0。
4. 2。
5. 6。
6. 整个缓存块。
7. 提前检查需求，保留原状态。
8. 乘以每个 token 的 K/V 有效字节并说明假设。

</details>

[研究题](research_questions.md) · [上游资料](references.md)
