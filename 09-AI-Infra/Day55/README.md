# Day 55 · 服务对照 · p95 延迟和输出吞吐怎么算

如果四条请求很快、一条很慢，只报平均值会让你看不到慢请求。今天既保存每条记录，也计算中位数、p95 和输出 token 吞吐。

## 1. Knowledge Framework

能写出 p95 的取法、吞吐的分子和分母，知道失败样本如何进入报告。先完成 [Day 54 的首段时间](../Day54/README.md)。

### 学习时间安排

| 环节 | 时间 | 产出 |
|---|---:|---|
| 手算五条记录 | 60 分钟 | 排序并找到 p95 |
| 定义吞吐窗口 | 75 分钟 | 核对令牌计数和批墙钟 |
| 查服务指标 | 45 分钟 | 对应客户端与引擎维度 |
| 运行回环实验 | 105 分钟 | 验证网络路径与失败记录 |
| 真实对照计划 | 75 分钟 | 固定配置和缓存状态 |
| 验收 | 40 分钟 | 读懂完整原始 CSV |

必做 400 分钟。选做 45 分钟，有支持的 GPU 环境时比较 1 与 4 个并发请求。

## 2. Fundamentals

用 nearest-rank 定义，先把 n 条成功延迟排序，再取从 1 开始第 `ceil(0.95*n)` 项。5 条样本为 10、11、12、13、90 ms 时，p95 取第 5 项，即 90 ms。中位数是 12 ms。

输出吞吐的分子是成功请求的实际生成 token 总数，分母是从整批开始到结束的墙钟秒数。并发请求的执行时间彼此重叠，因此分母用批次时钟。失败单独计数，并保留在原始 CSV。

## 3. Prerequisites

复习 [Day 52 的队列](../Day52/README.md) 和 [Day 54 计时口径](../Day54/README.md)。p95 的样本规模、排序策略和设备配置要与结果一起保存。

## 4. Source Code Analysis

[vLLM 的 Metrics 文档](https://docs.vllm.ai/en/latest/design/metrics.html) 说明服务端的计量指标。本课 [service_batch.py](examples/service_batch.py) 用客户端时钟和兼容流响应计算首段与完成延迟，SGLang 可用同一接口试验。

## 5. Project Practice

没有 GPU 时先用真实本机回环连接运行 [合成服务](examples/loopback_demo.py) 或 [CPU Notebook](experiments/day55_colab.ipynb)。用 vLLM 或 SGLang 跑实验时，按各课启动服务，把地址与模型名换成该服务的配置。

```bash
python -B 09-AI-Infra/Day55/examples/loopback_demo.py
python -B -m unittest discover -s 09-AI-Infra/Day55/tests -v
mkdir -p build/day55
python -B 09-AI-Infra/Day55/examples/service_batch.py --model Qwen/Qwen2.5-0.5B-Instruct --requests 10 --workers 2 --csv build/day55/vllm-run-a.csv
```

比较时先各做同样数量的手动预热。使用新的 CSV 文件名保留之前的记录。严谨的尾延迟结论要考虑样本数和分布。

## 6. Experimental Research

固定模型、客户端、模板、生成上限、预热与提示词。保持两端一致，分别比较并发度及引擎，保存每批 wall_seconds、原始 CSV、失败数和缓存条件。 [实验报告](experiment_report.md)

## 7. Research Extension

冷热请求可能影响首段延迟。将相同前缀和独立前缀分别作为工作负载记录，看收益出现在哪种运行条件。

## 8. Assessment

验收条件为三项 CPU 测试通过、八题至少答对六题，能手算 p95 并读懂失败占比。先写理由，再展开答案。

1. 5 条数据 nearest-rank p95 在第几个？
2. 统计 p95 时是否要另记失败？
3. 吞吐分子？
4. 吞吐分母？
5. 流式 TTFT 指标为何要声明客户端口径？
6. 两个引擎怎样控制提示？
7. 字数能用来算生成吞吐吗？
8. 回环测试证明什么？

<details>
<summary>参考答案</summary>

1. 第 5 个。
2. 要，记录失败数和原始失败条目。
3. 成功的实际输出 token 数相加。
4. 整个批次墙钟秒数。
5. 区分正文抵达与引擎内部事件。
6. 固定模型、模板、提示词和生成配置，核对实际 token 数。
7. 使用服务 usage 的 token 数。
8. 可发出请求、读事件、记录时点和汇总；真实 LLM 指标要实际运行。

</details>

[研究题](research_questions.md) · [上游资料](references.md)
