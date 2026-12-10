# Day 52 · Continuous Batching · 请求完成后空位怎么用

A 和 B 一起开始。B 一步就结束，A 还要三步。此时请求 C 到来。它是等 A 收尾，还是下一步就能进入空位？今天把两个策略画成可运行的时间线。

## 1. Knowledge Framework

能按到达、开始和完成三种时点读请求，能手算整批准入与逐步准入的差别。前置是 [Day 51 的单条请求](../Day51/README.md)。

### 学习时间安排

| 环节 | 时间 | 产出 |
|---|---:|---|
| 画三条请求 | 60 分钟 | 写出最早可用槽 |
| 阅读调度假设 | 75 分钟 | 区分步数与墙钟 |
| 读上游 | 45 分钟 | 定位 iteration-level scheduling |
| 运行模型 | 105 分钟 | 验证两种准入规则 |
| 控制实验 | 75 分钟 | 改变到达顺序和输出长度 |
| 自测 | 40 分钟 | 独立计算排队时间 |

必做 400 分钟。选做 40 分钟，给模型增加不同的 prefill 成本。

## 2. Fundamentals

本题有两个槽，每个活跃请求每步固定生成 1 项。A 在步 0 到达，需 4 项，B 同时到达，只需 1 项，C 在步 1 到达，需 2 项。用区间 `[开始,完成)` 记录。

| 策略 | A | B | C |
|---|---|---|---|
| 整批准入 | [0,4) | [0,1) | [4,6) |
| 逐步准入 | [0,4) | [0,1) | [1,3) |

逐步准入会在一个迭代完成后填补已腾出的槽。实际服务每步的时间并非固定，还要先做 prompt prefill，并受缓存块、内存和调度配置约束。

## 3. Prerequisites

回看 [Day 49 的 decode](../../08-LLM-Systems/Day49/README.md)。完成时间等于最后一步处理结束，而排队时间为开始减到达。

## 4. Source Code Analysis

读 [Orca](https://www.usenix.org/conference/osdi22/presentation/yu) 的迭代级调度，再对照 [batch_timeline.py](examples/batch_timeline.py) 的 admission。教学模型刻意固定每步成本，便于验证空位和请求时点。

## 5. Project Practice

运行 [CPU Notebook](experiments/day52_colab.ipynb) 或命令。先在纸上推导 C 的开始和结束，最后核对两个字典。

```bash
python -B 09-AI-Infra/Day52/examples/batch_timeline.py
python -B -m unittest discover -s 09-AI-Infra/Day52/tests -v
```

试着让 C 延迟到步 5，问此时两种策略是否仍给不同时间。

## 6. Experimental Research

固定同一组 job 输入和两个槽，对照开始、完成与排队。改到达时间和新生成 token 数，各找一条出现与不出现差异的情况。 [实验报告](experiment_report.md)

## 7. Research Extension

服务中的连续批处理与 prompt 长度、KV 缓存容量和 prefill 切块相互作用。用真实端到端数据时，先明确请求调度假设。

## 8. Assessment

验收条件为三项模拟测试通过、八题答对六题，并能准确追踪一个新请求什么时候填槽。先写理由，再展开答案。

1. B 在哪一步完成？
2. 整批准入何时补 C？
3. 逐步准入何时补 C？
4. C 的整批排队有几步？
5. 空位为何会出现？
6. 单次模仿的步数能作为真实毫秒吗？
7. 模型为什么同用两槽？
8. 还要观察什么限制？

<details>
<summary>参考答案</summary>

1. 第 1 个边界。
2. 步 4。
3. 步 1。
4. 3 步。
5. 同批请求长度不同。
6. 需实际计时和记录负载。
7. 固定容量让策略影响可比较。
8. prefill 成本、KV 缓存空间与运行时资源。

</details>

[研究题](research_questions.md) · [上游资料](references.md)
