# Day 53 · SGLang 与前缀缓存 · 只有开头一致才可复用

一条请求先提交 token `[2,5,8,9]`，第二条提交 `[2,5,4]`。先用手圈出两条的公共开头，再看服务为何有机会复用前两项已算过的 KV。

## 1. Knowledge Framework

能计算最长公共前缀，能从 trie（前缀树）观察复用与分支，能解释比较冷请求与重用请求时应控制哪些因素。前置为 [Day 49 的 KV](../../08-LLM-Systems/Day49/README.md)。

### 学习时间安排

| 环节 | 时间 | 产出 |
|---|---:|---|
| 手画前缀树 | 60 分钟 | 定位两条路径分叉点 |
| 缓存有效性 | 75 分钟 | 说明哪些 token 可复用 |
| 查 SGLang 资料 | 45 分钟 | 读 RadixAttention 与服务接口 |
| CPU 模型与服务体验 | 105 分钟 | 验证前缀，有环境时请求本机服务 |
| 对照实验 | 75 分钟 | 建立冷前缀与重用对照 |
| 自测 | 40 分钟 | 解释相同后缀为何不命中 |

必做 400 分钟。选做 40 分钟，为缓存容量加入淘汰规则。

## 2. Fundamentals

```text
起点 → 2 → 5 → 8 → 9
             └→ 4
```

第二条沿树走到 5，再遇到不同的 4，因此可以复用前两位置。`[7,5,8,9]` 虽然结尾和第一条相同，却在第一个 token 就不同。因果模型的后续 K/V 依赖已有上下文，必须比较从起点开始的 token 序列。真实系统还会限制缓存共享范围、容量和淘汰。

## 3. Prerequisites

看 [Day 50 的块表](../Day50/README.md) 和 [Day 51 的请求字段](../Day51/README.md)。比较真实请求时，要固定模型、聊天模板和 tokenizer。

## 4. Source Code Analysis

[SGLang 原始论文](https://arxiv.org/abs/2312.07104) 的 RadixAttention 按前缀管理 KV。当前 [prefix_model.py](examples/prefix_model.py) 用逐 token 的 trie 显示最长公共前缀，便于手算。真实服务的入口参见 [SGLang 发送请求指南](https://docs.sglang.io/docs/basic_usage/send_request)。

## 5. Project Practice

先运行 CPU 模型和 [Notebook](experiments/day53_colab.ipynb)。第二条请求预期重用 2 项。有可用 Linux/NVIDIA 环境时，可按 SGLang 官方说明安装并另开终端运行以下本机服务。

```bash
python -B 09-AI-Infra/Day53/examples/prefix_model.py
python -B -m unittest discover -s 09-AI-Infra/Day53/tests -v
python -m sglang.launch_server --model-path Qwen/Qwen2.5-0.5B-Instruct --host 127.0.0.1 --port 8001
```

启动后用 [Day 51 客户端](../Day51/README.md) 指向 `--base http://127.0.0.1:8001`，先查询模型列表再发请求。

## 6. Experimental Research

只改变前缀重合度，对照冷启动、公共前缀和同后缀三种情况。真实服务需记录加载、缓存配置、token 数和 TTFT。 [实验报告](experiment_report.md)

## 7. Research Extension

服务中同时存在多条请求，缓存空间有限时要淘汰一部分节点。探索 LRU 与频率策略对常见前缀与低频前缀的影响。

## 8. Assessment

验收条件为三项 CPU 模型测试通过，八题答对六题，能给指定 token 序列手算匹配长度。先写理由，再展开答案。

1. [2,5,4] 与 [2,5,8,9] 共享多少项？
2. [7,5,8,9] 与其共享多少前缀？
3. 为什么比较 token ID？
4. cache miss 后要做什么？
5. 加入新分支会覆盖原路径吗？
6. 服务启动是否等于证明有缓存收益？
7. 首 token 降低会受哪些其他因素影响？
8. CPU trie 能测真实显存吗？

<details>
<summary>参考答案</summary>

1. 2。
2. 0。
3. 模型输入以 token 为单位。
4. 处理前缀匹配位置之后的新 token。
5. 会保留原路径并增添新边。
6. 需要实际构造冷/暖对照并采集。
7. 调度、预填、编译热身和传输。
8. 它展示匹配逻辑，真实 GPU 内存另测。

</details>

[研究题](research_questions.md) · [上游资料](references.md)
