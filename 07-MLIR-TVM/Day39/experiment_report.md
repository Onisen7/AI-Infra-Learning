# Day 39 · 真实 MLIR 转换逐阶段记录

## 方法

用 [命令](README.md#5-project-practice) 保存 source、linalg、buffers、loops 四份输出。比较算子形式、函数边界上的类型、循环和实际写回。对比 2×3 与 3×5，再准备一个错误的广播轴。

## 已验证

Windows、Python 3.12、IREE 编译器 3.14.0。三项测试通过，真实 iree-opt 执行了三个 pass，最终模块通过验证，错误轴被拒绝。**Experiment Verified（CPU 侧转换结构）**。数值执行属于下一课；性能测量留待实跑。[模板](results/lowering-template.csv)
