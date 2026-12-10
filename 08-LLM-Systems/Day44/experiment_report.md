# Day 44 · 单头注意力对拍

使用 [主课命令](README.md#5-project-practice) 固定数据，分别打开和关闭因果限制。手工验证第一行，检查权重行和，再与 CPU 版 PyTorch SDPA 对拍。Python 3.12、PyTorch 2.15.0+cpu 的三项测试通过。**Experiment Verified（CPU 功能）**。没有 CUDA 或速度样本。[结果模板](results/attention-template.csv)
