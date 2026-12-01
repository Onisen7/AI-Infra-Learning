
# AI-Infra-Learning

用 56 天的项目实践建立 GPU 算子开发与优化、AI Compiler、LLM Systems 和 AI Infra 的工程与研究能力。每日约 6–8 小时，从可运行的项目入手，用 AI Coding 辅助理解代码，再按实验需要补齐 C/C++、Python、数学和计算机体系结构。

本地无 NVIDIA 独立显卡。C++、NumPy、PyTorch CPU 和 Numba CUDA Simulator 可用于理解和验证逻辑。真实 CUDA 编译及 GPU 测量在 Google Colab、LeetGPU、Kaggle 或租用的 GPU 上进行，按平台能力选择任务。

## 课程导航

| 阶段 | 天数 | 方向与项目 |
|---|---|---|
| 1 | 1–7 | GPU Architecture、CUDA Programming Model · [GPU-Puzzles](https://github.com/srush/GPU-Puzzles) |
| 2 | 8–14 | CUDA Kernel Development · [LeetGPU](https://leetgpu.com/) 和 CUDATutorial |
| 3 | 15–21 | Kernel Optimization · [SGEMM_CUDA](https://github.com/siboehm/SGEMM_CUDA)、[LeetCUDA](https://github.com/DefTruth/LeetCUDA) |
| 4 | 22–28 | Triton、Operator Fusion · [Triton-Puzzles](https://github.com/gpu-mode/Triton-Puzzles) |
| 5 | 29–35 | Compiler Fundamentals、LLVM IR · [LLVM Kaleidoscope](https://llvm.org/docs/tutorial/) |
| 6 | 36–42 | MLIR、TVM、AI Compiler · [MLIR Toy](https://mlir.llvm.org/docs/Tutorials/Toy/)、Mini Tensor Compiler |
| 7 | 43–49 | PyTorch、Transformer、LLM Systems · [nanoGPT](https://github.com/karpathy/nanoGPT) |
| 8 | 50–56 | AI Infra、LLM Inference Engine · [vLLM](https://github.com/vllm-project/vllm)、[SGLang](https://github.com/sgl-project/sglang) |

- [Day 1 · GPU 与 CUDA 初识](01-GPU-Architecture/Day01/README.md) · Completed，由学习者确认。
- [Day 2 · CUDA 编程模型和线程调度](01-GPU-Architecture/Day02/README.md) · In Progress。
- [56 天路线](ROADMAP.md) · [学习进度与实验状态](PROGRESS.md) · [维护规范](AGENTS.md)。
- [GPU 基础](knowledge-base/gpu/warp.md) · [C++ 基础](knowledge-base/cpp/arrays.md) · [体系结构基础](knowledge-base/computer-architecture/instruction-execution.md)。

## 运行实验

- Day 1 从串行 C++ 和 NumPy 开始，按课程命令在本地运行。用 [PyTorch notebook](01-GPU-Architecture/Day01/experiments/cpu_gpu_benchmark.ipynb) 比较 CPU、GPU 数据驻留和 GPU 端到端时间。
- Day 2 可在本地运行 [Numba CUDA Simulator 练习](01-GPU-Architecture/Day02/gpu_puzzles/README.md)，并在 GPU 环境用 [Colab notebook](01-GPU-Architecture/Day02/experiments/day02_colab.ipynb) 编译 CUDA C++ 和测试 Block Size。
- 两个 notebook 都从 Colab 的文件面板上传本仓库相应源文件，具体清单在 notebook 中。启用 GPU 运行时前可以先查看课程的 [Day 1 实验说明](01-GPU-Architecture/Day01/experiment_report.md) 与 [Day 2 实验说明](01-GPU-Architecture/Day02/experiment_report.md)。

当前已完成 **1/56（约 1.79%）**。Day 3–56 为 Pending。真实测量记录见各课程实验报告和结果表。

其他开源参考包括 [NVIDIA CUDA Samples](https://github.com/NVIDIA/cuda-samples) 和 [GPU MODE Lectures](https://github.com/gpu-mode/lectures)。
