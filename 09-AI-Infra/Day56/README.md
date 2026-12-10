# Day 56 · 56 天总复盘 · 从一个地址到一条服务请求

想象三条请求同时遇到慢响应。可能是内存取了更多字节，也可能是计算没有填满设备，或者请求在排队。今天选一个能亲手跑的例子，把假设、证据和结论连起来。

## 1. Knowledge Framework

能给每个阶段找到一个可复现实验，能区分算法正确性、CPU 模型、GPU 测量与服务规模验证。先运行 [Day 55 的本机回环](../Day55/README.md)，再完成跨阶段复盘。

### 学习时间安排

| 环节 | 时间 | 产出 |
|---|---:|---|
| 按路线找证据 | 65 分钟 | 四个主题各写一条已有证据 |
| 设备与服务分层 | 75 分钟 | 写清时钟、字节和输出个数 |
| 复查上游 | 45 分钟 | 找到模块、缓存和调度边界 |
| 本机验收 | 100 分钟 | 跑完综合例并解释输出 |
| 真实实验设计 | 80 分钟 | 提出可证伪的瓶颈假设 |
| 最终复习 | 40 分钟 | 在新场景中独立应用 |

必做 405 分钟。选做 45 分钟，有支持环境时申请真实 GPU 进行成对验证。

## 2. Fundamentals

| 复盘主题 | 先做的一个动作 | 起点 |
|---|---|---|
| GPU 与 Kernel | 手算 65 项的末块，再解释 sector 与缓存 | [Day 03](../../01-GPU-Architecture/Day03/README.md)、[Day 14](../../02-CUDA-Basics/Day14/README.md) |
| 性能与编译 | 固定形状和参考，把优化前后 IR 或 kernel 输出对拍 | [Day 21](../../04-Kernel-Optimization/Day21/README.md)、[Day 35](../../06-LLVM-Compiler/Day35/README.md)、[Day 42](../../07-MLIR-TVM/Day42/README.md) |
| 小模型 | 解释每条张量轴，逐步对拍带缓存和完整前缀 | [Day 45](../../08-LLM-Systems/Day45/README.md)、[Day 49](../../08-LLM-Systems/Day49/README.md) |
| 服务 | 记录缓存块、准入时点、首段、吞吐和 p95 | [Day 50](../Day50/README.md)、[Day 55](../Day55/README.md) |

先写清楚问题发生在哪个边界。如果客户端看到首段正文慢，可分别查 prefill、排队、网络和缓存。若手头证据只有 CPU 回环，就能核对计时逻辑和协议，真实模型性能需要在对应的引擎和硬件上测。

## 3. Prerequisites

保留你已经测过的真实文件及命令。复盘可先挑一个子课完成，再链接自己的证据。课程产出、个人学习验收和实验状态分别记录。

## 4. Source Code Analysis

回查 [PagedAttention](https://arxiv.org/abs/2309.06180) 的逻辑块映射、[Orca](https://www.usenix.org/conference/osdi22/presentation/yu) 的迭代调度和 [SGLang](https://arxiv.org/abs/2312.07104) 的前缀复用。打开 [serving_review.py](examples/serving_review.py)，逐项对应 CPU 模拟和本机真实 HTTP 夹具。

## 5. Project Practice

运行 [CPU Notebook](experiments/day56_colab.ipynb) 或下列命令。先手算 A 的位置 4、请求 C 的开始和前缀可复用长度，然后核查 JSON 的每项数据来源。

```bash
python -B 09-AI-Infra/Day56/examples/serving_review.py
python -B -m unittest discover -s 09-AI-Infra/Day56/tests -v
```

在支持的 GPU 环境再按 [Day 55 对照流程](../Day55/README.md#5-project-practice) 跑 vLLM 和 SGLang，保留原始结果。

## 6. Experimental Research

将证据写成四列：假设、控制变量、可观测指标、结果范围。先做同设置下的正确性对拍，再比较冷前缀、共享前缀或不同并发。 [实验报告](experiment_report.md)

## 7. Research Extension

下一项专项实践可任选一条路线。Kernel 路线在一个形状族上完成 GPU 对拍和归因；编译路线追踪一次张量算子 lowering；服务路线在同模型和硬件上记录两套引擎的首段、吞吐和尾延迟。

## 8. Assessment

验收条件为综合脚本与测试通过，八题至少独立答对六题，并完成一份注明观测范围的实验记录。先写理由，再展开答案。

1. 65 个元素、每块 32 个线程要几个块？
2. 为什么扇区数不能直接推断实际显存流量？
3. 为什么 verifier 后仍对拍数值？
4. 单步 decode 比重算少做了什么？
5. 何种情况可通过前缀缓存复用？
6. C 的模拟排队差异来自哪里？
7. 服务吞吐分母怎么算？
8. 合成回环的延迟可作为真实引擎结论吗？

<details>
<summary>参考答案</summary>

1. 3。
2. 缓存会复用曾取回的扇区。
3. 合法 IR 仍可表达算错的程序。
4. 历史位置的 K/V 可复用。
5. 同条件下 token 从起点连续匹配。
6. 连续批处理能在迭代边界补空位。
7. 使用整批墙钟秒数。
8. 它用于协议与计时验收，真实引擎需要另测。

</details>

[研究题](research_questions.md) · [上游资料](references.md)
