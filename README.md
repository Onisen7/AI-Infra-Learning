
# AI-Infra-Learning

用 56 天的项目实践建立 GPU 算子开发与优化、AI Compiler、LLM Systems 和 AI Infra 的工程与研究能力。每日约 6–8 小时，从可运行的项目入手，用 AI Coding 辅助理解代码，再按实验需要补齐 C/C++、Python、数学和计算机体系结构。

本地无 NVIDIA 独立显卡。C++、NumPy、PyTorch CPU 和 Numba CUDA Simulator 可用于理解和验证逻辑。真实 CUDA 编译及 GPU 测量在 Google Colab、LeetGPU、Kaggle 或租用的 GPU 上进行，按平台能力选择任务。

## 课程导航

| 阶段 | 天数 | 方向与项目 |
|---|---|---|
| 1 | 1–7 | GPU Architecture、CUDA Programming Model · [GPU-Puzzles](https://github.com/srush/GPU-Puzzles) |
| 2 | 8–14 | CUDA Kernel Development · [LeetGPU](https://leetgpu.com/) 和 CUDATutorial |
| 3 | 15–21 | Kernel Optimization · [SGEMM_CUDA](https://github.com/siboehm/SGEMM_CUDA)、[LeetCUDA](https://github.com/xlite-dev/LeetCUDA) |
| 4 | 22–28 | Triton、Operator Fusion · [Triton-Puzzles](https://github.com/gpu-mode/Triton-Puzzles) |
| 5 | 29–35 | Compiler Fundamentals、LLVM IR · [LLVM Kaleidoscope](https://llvm.org/docs/tutorial/) |
| 6 | 36–42 | MLIR、TVM、AI Compiler · [MLIR Toy](https://mlir.llvm.org/docs/Tutorials/Toy/)、Mini Tensor Compiler |
| 7 | 43–49 | PyTorch、Transformer、LLM Systems · [nanoGPT](https://github.com/karpathy/nanoGPT) |
| 8 | 50–56 | AI Infra、LLM Inference Engine · [vLLM](https://github.com/vllm-project/vllm)、[SGLang](https://github.com/sgl-project/sglang) |

- [Day 1 · GPU 与 CUDA 初识](01-GPU-Architecture/Day01/README.md)
- [Day 2 · CUDA 编程模型和线程调度](01-GPU-Architecture/Day02/README.md)
- [Day 3 · 全局内存与合并访问](01-GPU-Architecture/Day03/README.md)
- [Day 4 · Shared Memory 与 barrier](01-GPU-Architecture/Day04/README.md)
- [Day 5 · Warp 分歧](01-GPU-Architecture/Day05/README.md)
- [Day 6 · Reduction 基础](01-GPU-Architecture/Day06/README.md)
- [Day 7 · GPU-Puzzles 小结](01-GPU-Architecture/Day07/README.md)
- [Day 8 · LeetGPU 入门与测试](02-CUDA-Basics/Day08/README.md)
- [Day 9 · CUDA 错误模型](02-CUDA-Basics/Day09/README.md)
- [Day 10 · 二维索引](02-CUDA-Basics/Day10/README.md)
- [Day 11 · Naive transpose](02-CUDA-Basics/Day11/README.md)
- [Day 12 · 两段设备归约](02-CUDA-Basics/Day12/README.md)
- [Day 13 · CUDA Streams 与异步传输](02-CUDA-Basics/Day13/README.md)
- [Day 14 · CUDA Kernel 阶段验收](02-CUDA-Basics/Day14/README.md)
- [Day 15 · 朴素 FP32 SGEMM 基线](04-Kernel-Optimization/Day15/README.md)
- [Day 16 · Shared Memory 分块 SGEMM](04-Kernel-Optimization/Day16/README.md)
- [Day 17 · Register Tiling 与每线程多输出](04-Kernel-Optimization/Day17/README.md)
- [Day 18 · 合并访问、对齐与向量化](04-Kernel-Optimization/Day18/README.md)
- [Day 19 · Roofline 与 GPU Profiling](04-Kernel-Optimization/Day19/README.md)
- [Day 20 · SGEMM 参数搜索](04-Kernel-Optimization/Day20/README.md)
- [Day 21 · SGEMM 与 LeetCUDA 阶段复盘](04-Kernel-Optimization/Day21/README.md)
- [Day 22 · Triton Program ID 与 mask](05-Triton/Day22/README.md)
- [Day 23 · Triton 二维 stride 与布局](05-Triton/Day23/README.md)
- [Day 24 · Triton Row Reduction 与 Broadcast](05-Triton/Day24/README.md)
- [Day 25 · 数值稳定的 Triton Softmax](05-Triton/Day25/README.md)
- [Day 26 · Triton Operator Fusion](05-Triton/Day26/README.md)
- [Day 27 · Triton Autotune 与配置 Key](05-Triton/Day27/README.md)
- [Day 28 · Triton-Puzzles 与 CUDA 对照](05-Triton/Day28/README.md)
- [Day 29 · 从字符到 Token](06-LLVM-Compiler/Day29/README.md)
- [Day 30 · 运算符优先级与 AST](06-LLVM-Compiler/Day30/README.md)
- [Day 31 · AST 求值与变量绑定](06-LLVM-Compiler/Day31/README.md)
- [Day 32 · 将 AST 翻译成 LLVM IR](06-LLVM-Compiler/Day32/README.md)
- [Day 33 · LLVM 优化前后执行对拍](06-LLVM-Compiler/Day33/README.md)
- [Day 34 · LLVM 控制流与 Phi](06-LLVM-Compiler/Day34/README.md)
- [Day 35 · LLVM 阶段验收](06-LLVM-Compiler/Day35/README.md)
- [Day 36 · MLIR Toy 与张量形状](07-MLIR-TVM/Day36/README.md)
- [Day 37 · MLIR 方言与张量加法](07-MLIR-TVM/Day37/README.md)
- [Day 38 · MLIR 广播与形状验证](07-MLIR-TVM/Day38/README.md)
- [Day 39 · MLIR 降层与循环](07-MLIR-TVM/Day39/README.md)
- [Day 40 · 用 IREE 实际执行 MLIR](07-MLIR-TVM/Day40/README.md)
- [Day 41 · TVM 调度与列分块](07-MLIR-TVM/Day41/README.md)
- [Day 42 · 迷你张量编译器](07-MLIR-TVM/Day42/README.md)
- [Day 43 · PyTorch 张量与 Token 嵌入](08-LLM-Systems/Day43/README.md)
- [Day 44 · 单头因果注意力](08-LLM-Systems/Day44/README.md)
- [Day 45 · 多头注意力的张量轴](08-LLM-Systems/Day45/README.md)
- [Day 46 · nanoGPT 数据与错位标签](08-LLM-Systems/Day46/README.md)
- [Day 47 · 小型 GPT 前向与训练损失](08-LLM-Systems/Day47/README.md)
- [Day 48 · PyTorch CPU 训练与逐步生成](08-LLM-Systems/Day48/README.md)
- [Day 49 · KV Cache 和推理复盘](08-LLM-Systems/Day49/README.md)
- [Day 50 · vLLM PagedAttention 的 KV 分块](09-AI-Infra/Day50/README.md)
- [Day 51 · vLLM 服务请求与回复](09-AI-Infra/Day51/README.md)
- [Day 52 · Continuous Batching 时间线](09-AI-Infra/Day52/README.md)
- [Day 53 · SGLang 与前缀缓存](09-AI-Infra/Day53/README.md)
- [Day 54 · 流式首段与结束计时](09-AI-Infra/Day54/README.md)
- [Day 55 · 服务对照、吞吐与 p95](09-AI-Infra/Day55/README.md)
- [Day 56 · 56 天路线总复盘](09-AI-Infra/Day56/README.md)
- [56 天路线](ROADMAP.md) · [学习进度与实验状态](PROGRESS.md) · [维护规范](AGENTS.md)。
- [GPU 基础](knowledge-base/gpu/warp.md) · [C++ 基础](knowledge-base/cpp/arrays.md) · [体系结构基础](knowledge-base/computer-architecture/instruction-execution.md)。

## 运行实验

- Day 1 从串行 C++ 和 NumPy 开始，按课程命令在本地运行。用 [PyTorch notebook](01-GPU-Architecture/Day01/experiments/cpu_gpu_benchmark.ipynb) 比较 CPU、GPU 数据驻留和 GPU 端到端时间。
- Day 2 可在本地运行 [Numba CUDA Simulator 练习](01-GPU-Architecture/Day02/gpu_puzzles/README.md)，并在 GPU 环境用 [Colab notebook](01-GPU-Architecture/Day02/experiments/day02_colab.ipynb) 编译 CUDA C++ 和测试 Block Size。
- 两个 notebook 都从 Colab 的文件面板上传本仓库相应源文件，具体清单在 notebook 中。启用 GPU 运行时前可以先查看课程的 [Day 1 实验说明](01-GPU-Architecture/Day01/experiment_report.md) 与 [Day 2 实验说明](01-GPU-Architecture/Day02/experiment_report.md)。

课程、学习和实验的最新状态见 [进度页](PROGRESS.md)。实际测量见各课实验报告与结果表。

其他开源参考包括 [NVIDIA CUDA Samples](https://github.com/NVIDIA/cuda-samples) 和 [GPU MODE Lectures](https://github.com/gpu-mode/lectures)。

## 项目学习 Skill

在本仓库的 Codex 会话调用 [AI Infra Research Learning](.agents/skills/ai-infra-learning/SKILL.md)。单独输入 `$ai-infra-learning` 即进入 next，每次补齐一天的课程、代码、实验方案和研究题，验证后按会话权限通过独立分支和 PR 归档。

| 调用示例 | 用途 |
|---|---|
| `$ai-infra-learning next` / `$ai-infra-learning day 3` | 生成下一课或查找、生成指定课 |
| `$ai-infra-learning complete day 2` | 确认 Day 2 已学完，更新个人学习状态 |
| `$ai-infra-learning review day 2` / `$ai-infra-learning weekly` | 单日复习或周复盘 |
| `$ai-infra-learning research memory coalescing` / `$ai-infra-learning paper <URL>` | 专项研究或论文精读 |
| `$ai-infra-learning experiment` / `$ai-infra-learning debug` | 分析实际实验或调试当前练习 |
| `$ai-infra-learning status` / `$ai-infra-learning audit` | 只读查看进度或输出仓库审查 |

从仓库根目录可用 Python 3.10 或更新版本运行 [Skill 脚本](.agents/skills/ai-infra-learning/scripts/)。

```bash
python -B .agents/skills/ai-infra-learning/scripts/get_next_day.py
python -B .agents/skills/ai-infra-learning/scripts/update_progress.py check
python -B .agents/skills/ai-infra-learning/scripts/check_links.py
python -B -m unittest discover -s .agents/skills/ai-infra-learning/tests -v
```

[progress.json](progress.json) 是进度源，`PROGRESS.md` 由工具生成。状态修改默认预览，加 `--apply` 才落盘。需要外部发布时使用当前会话已授权的 GitHub 连接。若找不到 Skill，请确认 Codex 已打开本仓库，必要时重启 Codex。
