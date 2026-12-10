# Day 51 · vLLM 服务入口 · 一条请求要核对哪些字段

假设一条回答只有「示例」两个字，服务却报告生成了四个 token。今天把请求、返回文本和 usage 分开读，建立后续压测共同的请求口径。

## 1. Knowledge Framework

能定位模型名、消息列表、生成上限、返回文本和 token 计数，能在有支持的环境对本机 vLLM 发送单条请求。先看 [Day 50 的缓存概念](../Day50/README.md)。

### 学习时间安排

| 环节 | 时间 | 产出 |
|---|---:|---|
| 拆请求和回包 | 60 分钟 | 给每个字段标含义 |
| 模型与计数 | 70 分钟 | 区分用户可见字符与 token |
| 查 vLLM 文档 | 50 分钟 | 定位兼容接口 |
| 运行与诊断 | 100 分钟 | 跑本地样例，有 GPU 时发真实请求 |
| 记录实验 | 75 分钟 | 保留环境和 usage |
| 自测 | 40 分钟 | 检查缺字段的回包 |

必做 395 分钟。选做 45 分钟，比较同一文本的两种 tokenizer。

## 2. Fundamentals

```text
client → model + messages + max_tokens → 本机服务
client ← choices[0].message.content + usage ← 服务
```

模型名选哪个本地模型。messages 描述聊天输入。max_tokens 限制新生成的 token 数。回包的 prompt_tokens 和 completion_tokens 反映服务的 tokenizer 和实际生成量。字符数来自文本显示，数 token 时读取服务 usage。

## 3. Prerequisites

理解 [Day 46 的 token/编号](../../08-LLM-Systems/Day46/README.md)。本课客户端使用 Python 标准库，仅访问回环地址。真实服务需具备相应后端和模型内存。

## 4. Source Code Analysis

查 [vLLM 兼容服务文档](https://docs.vllm.ai/en/stable/serving/online_serving/openai_compatible_server/) 中的启动和 Chat Completions 示例。阅读 [chat_probe.py](examples/chat_probe.py) 的请求 JSON 与 `decode_reply`，找不到 usage 时会报清楚缺失。

## 5. Project Practice

先运行 CPU 测试或 [Notebook](experiments/day51_colab.ipynb)，检查人工构造的回复。真实服务在另一个 Linux/NVIDIA 环境终端按 vLLM 官方文档安装后启动，模型可用小型 `Qwen/Qwen2.5-0.5B-Instruct`。本地验证不需要下载模型。

```bash
python -B 09-AI-Infra/Day51/examples/reply_teaching.py
python -B -m unittest discover -s 09-AI-Infra/Day51/tests -v
vllm serve Qwen/Qwen2.5-0.5B-Instruct --host 127.0.0.1 --port 8000 --max-model-len 1024
```

服务启动后，在客户端同样的机器另开终端运行 `curl http://127.0.0.1:8000/v1/models` 确认模型 ID，再运行。

```bash
python -B 09-AI-Infra/Day51/examples/chat_probe.py --model Qwen/Qwen2.5-0.5B-Instruct
```

## 6. Experimental Research

固定模型、prompt、上限与 temperature。记录服务版本、可用后端、原始 usage 和错误码，真实时延与模拟回复分开。 [实验报告](experiment_report.md)

## 7. Research Extension

下一课会让不同长度的请求排队。做比较前先证明每条请求的输入和输出数量用的是相同口径。

## 8. Assessment

验收条件为三项 CPU 测试通过，八题至少答对六题，能从一条回包独立识别输出 token 数。先写理由，再展开答案。

1. 哪个路由用于聊天？
2. 哪里查可用模型 ID？
3. temperature=0 的目的是？
4. max_tokens 限制什么？
5. 实际输出 token 数从哪取？
6. 如何处理 usage 缺失？
7. 一项文字等于几个 token？
8. 真实服务要保存哪三种环境要素？

<details>
<summary>参考答案</summary>

1. /v1/chat/completions。
2. /v1/models。
3. 采用确定性更强的选择设置。
4. 新生成 token 上限。
5. usage.completion_tokens。
6. 当前客户端明确报错和保留原回包事实。
7. 由 tokenizer 和上下文决定。
8. 模型及版本、引擎及配置、硬件环境。

</details>

[研究题](research_questions.md) · [上游资料](references.md)
