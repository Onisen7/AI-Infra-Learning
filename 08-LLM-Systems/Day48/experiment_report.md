# Day 48 · 小模型训练与续写

## 方法与结果

按 [主课命令](README.md#5-project-practice) 在 Windows CPU、Python 3.12 和 PyTorch 2.15.0+cpu 上运行。种子为 7，训练 40 步，使用四个错位窗口，固定提示为 ab。Notebook 在本机一次运行中记录到训练批 loss 从 1.538419 降到 0.000463，输入和新增六个字符合起来是 `abcdabcd`。三项测试还覆盖新增 10 个字符及空提示错误。**Experiment Verified（CPU 功能）**。此数据是教学训练集，泛化需另测。[记录模板](results/training-template.csv)
