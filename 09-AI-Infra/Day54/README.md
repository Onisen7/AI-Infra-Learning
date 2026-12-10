# Day 54 · 流式服务测量 · 什么时候才算收到首 token

服务先说「接下来的消息来自 assistant」，过一会儿才发来第一个字，再继续输出。测首段时间时，该停在哪一刻？今天把流里的信号逐个分清。

## 1. Knowledge Framework

能区分角色元数据、正文、usage 和结束事件，能用同一计时起点计算首段和完成时间。复习 [Day 51 的回复字段](../Day51/README.md)。

### 学习时间安排

| 环节 | 时间 | 产出 |
|---|---:|---|
| 读一段小流 | 60 分钟 | 找出首段正文及结束事件 |
| 定计时口径 | 75 分钟 | 标出客户端三个时刻 |
| 读协议文档 | 45 分钟 | 核对 SSE 帧和行分隔 |
| 运行与诊断 | 100 分钟 | 验证测试时钟和截断错误 |
| 服务实验 | 75 分钟 | 有真实服务时留一条流式证据 |
| 自测 | 40 分钟 | 说明哪些计时可以比较 |

必做 395 分钟。选做 40 分钟，观察流式片段与模型 token 的不同。

## 2. Fundamentals

```text
0 ms     客户端发起请求
         收到 role=assistant 的元数据
200 ms   收到第一段非空正文
         收到其余正文和 usage
500 ms   收到 [DONE]
```

按这节课的客户端口径，首段可见正文时间为 200 ms，完成时间为 500 ms。这个示例的时钟是人工设置的。真实 HTTP 数据常用 Server-Sent Events（SSE）传输，正文和 usage 可出现在不同事件。可见片段不一定与引擎内部的 token 事件一一对应，输出 token 数仍读取 usage。

## 3. Prerequisites

复习 [Day 01 的计时边界](../../01-GPU-Architecture/Day01/README.md) 与 [Day 51](../Day51/README.md)。使用单调时钟算间隔。保持相同请求参数才能公平比较。

## 4. Source Code Analysis

查看 [WHATWG SSE 规范](https://html.spec.whatwg.org/multipage/server-sent-events.html) 中 data 行和空行的处理。[stream_metrics.py](examples/stream_metrics.py) 读取兼容接口的 data 事件并分别记录正文到达和结束的时点。

## 5. Project Practice

先运行固定时钟和 [CPU Notebook](experiments/day54_colab.ipynb)。有 [vLLM](../Day51/README.md) 或 [SGLang](../Day53/README.md) 本地服务后，再用模型名执行第三条。

```bash
python -B 09-AI-Infra/Day54/examples/fixed_stream.py
python -B -m unittest discover -s 09-AI-Infra/Day54/tests -v
python -B 09-AI-Infra/Day54/examples/stream_metrics.py --base http://127.0.0.1:8000 --model Qwen/Qwen2.5-0.5B-Instruct
```

若流结束且缺 usage，先核对引擎对应版本是否支持 `stream_options.include_usage`。截断和缺字段都应保留为失败样本。

## 6. Experimental Research

用固定时钟先核对角色事件、首段正文、usage 与 DONE。真实环境保存首段与完成时长，以及当次模型和请求长度。 [实验报告](experiment_report.md)

## 7. Research Extension

下一课从多个请求的原始记录计算中位和 p95。短期内先保证每条成功或失败都能被独立核验。

## 8. Assessment

验收条件为三项 CPU 测试通过，八题答对六题，能手工找出首段时间和完成时点。先写理由，再展开答案。

1. 角色事件能当作首段正文吗？
2. 示例首段时间是多少？
3. 完成时间是多少？
4. SSE 空行起什么作用？
5. 总时长涵盖哪些阶段？
6. 正文字符数能代替 usage 吗？
7. 没等到 DONE 怎样处理？
8. 为什么与服务端 TTFT 要区分？

<details>
<summary>参考答案</summary>

1. 需要等非空的 content。
2. 200 ms。
3. 500 ms。
4. 结束当前事件。
5. 客户端到请求末尾，包含请求、排队和计算等。
6. 真实输出 token 数取 usage。
7. 记为截断失败。
8. 客户端观测还包含网络、缓冲及文本呈现。

</details>

[研究题](research_questions.md) · [上游资料](references.md)
