# Day 32 · 生成与验证 LLVM IR

## 问题与方法

先手写 2+3*4 的结果依赖，再用 [课程命令](README.md#5-project-practice) 生成 IR 并比较指令的类型和顺序。变量为常量、参数、负号和 64 位边界。保存输入、IR 和验证器实际输出。

## 验证范围

Windows、Python 3.12、llvmlite 0.49.0（LLVM 22.1.0）。四项测试通过，其中一项实际调用 LLVM 验证三种模块。**Experiment Verified（CPU 功能）**。本课观察模块合法性和生成行为。生成耗时及运行时性能留待实际测量。[记录模板](results/ir-template.csv)
