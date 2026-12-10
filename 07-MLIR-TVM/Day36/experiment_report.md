# Day 36 · 字面量和形状对照

## 实验问题

同一批数按不同方式分行时，模型是否保留各维长度？什么错误能在 AST 前发现？

## 方法与结果

按 [课程命令](README.md#5-project-practice) 输入 2×3、3×2 和不规则矩形。比较 shape、展平序列与报错位置。Python 3.12 的三项 CPU 测试通过。**Experiment Verified（CPU 功能）**。此练习验证上游启发下的 Python 教学模型，MLIR 解析在下一课执行。无性能采样。[结果模板](results/shape-template.csv)
