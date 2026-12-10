# Day 34 · 两条路径和一个汇合点

## 问题与方法

手算小整数的路径和结果，对照 [本课命令](README.md#5-project-practice) 的本机运行。对小正数、零和负数及两端有符号极值检查返回值。让 LLVM 验证器处理缺少一组 phi 输入的 IR，记录失败属于结构约束。

## 已验证

Windows CPU、Python 3.12、llvmlite 0.49.0 / LLVM 22.1.0。三项 CPU 测试通过，覆盖分支、64 位极值和缺前驱的 phi。**Experiment Verified（CPU 功能）**。性能分析需在保留原始条件分支与对照实现后另做。[记录模板](results/branch-template.csv)
