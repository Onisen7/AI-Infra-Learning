# Day 45 · 多头形状和参考对拍

在 [练习](README.md#5-project-practice) 上固定两个 batch、两个 head 和三个 token，把单头结果写回原通道切片，再与批量 SDPA 对照。更换通道数测试形状拒绝。Windows CPU、Python 3.12、PyTorch 2.15.0+cpu 的三项测试通过。**Experiment Verified（CPU 功能）**。未测 GPU 性能。[结果模板](results/head-template.csv)
