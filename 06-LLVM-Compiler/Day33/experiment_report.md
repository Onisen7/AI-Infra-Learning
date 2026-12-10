# Day 33 · LLVM 验证与执行对拍

## 实验问题

测试 LLVM verifier 能接受合法文本，独立解释器能捕获结果错误。观察 InstCombine 对常量案例的变换。

## 方法与结果

用 [课程命令](README.md#5-project-practice) 对同一输入记录解释器、原始 IR 和优化后 IR 的值。有参数时为两条 IR 路径传相同绑定。分别保存优化前后 IR。Windows CPU、Python 3.12、llvmlite 0.49.0 / LLVM 22.1.0 的四项测试通过，覆盖常量折叠、负数和回绕、错误常量、错误调用参数数量。**Experiment Verified（CPU 功能）**。

本课的通过证据为精确整数和实际运行，计时留待记录。[结果模板](results/compare-template.csv)
