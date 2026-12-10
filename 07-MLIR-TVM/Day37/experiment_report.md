# Day 37 · 张量加法与真实 MLIR 验证

## 问题与方法

按 [主课命令](README.md#5-project-practice) 比较合法矩形、同元素数但形状不同、错误返回类型。基线为纸笔逐项加法。核对类型、SSA 名称和真实 verifier 的状态。结构验证与 CPU 数值执行有不同的证据。

## 结果

Windows、Python 3.12、IREE MLIR 绑定 3.14.0。三个测试通过，其中一个调用真实 MLIR 验证器检查合法和错误返回类型。**Experiment Verified（CPU 侧结构与诊断）**。[记录模板](results/verification-template.csv)
