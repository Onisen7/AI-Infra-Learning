# Day 48 · 小模型训练与续写

## 方法与结果

按 [主课命令](README.md#5-project-practice) 在 Python 3.12 和 PyTorch 2.15.0+cpu 上运行。种子为 7，训练 40 步，使用四个错位窗口，固定提示为 ab。三项测试实际检查训练批 loss 降到初始四分之一以下、10 个新增 token 的顺序和空提示错误。**Experiment Verified（CPU 功能）**。准确 loss 小数从本机输出采集。此数据是教学训练集，泛化需另测。[记录模板](results/training-template.csv)
