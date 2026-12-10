# Day 40 · IREE CPU 数值验收

## 方法与结果

按 [课程命令](README.md#5-project-practice) 运行 2×3、3×1、舍入边界与错误向量。参考使用 Python 的列索引和显式 f32 舍入。输入、输出和调用后的输入状态均核对。Windows CPU、Python 3.12、IREE 3.14.0 三项测试通过。**Experiment Verified（CPU 实际执行）**。

本机代码在运行时生成，模板预留额外计时，不提交 VMFB 或编译产物。[结果模板](results/runtime-template.csv)
