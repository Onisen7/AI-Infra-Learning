# Day 38 · 广播轴和验证

## 实验问题

形状是否能明确哪一维被扩展？错误由哪一层发现？

## 方法与结果

用 [练习命令](README.md#5-project-practice) 对拍矩阵和偏置坐标，然后分别修改向量长度与 IR dimensions。基线为 Python 逐项参考，使用 f32 舍入。Windows、Python 3.12、IREE 3.14.0 的三项测试通过，包含真实 MLIR 的有效与无效模块验证。**Experiment Verified（CPU 功能和结构）**。机器代码数值执行留到后续课。[结果模板](results/broadcast-template.csv)
