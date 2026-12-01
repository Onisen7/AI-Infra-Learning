# Instruction Execution（指令执行）

## 概念

流水线重叠不同指令的阶段。分支预测提前选择取指路径。乱序执行可让独立指令先发射并维持架构可见结果。

## 学习用途

比较 CPU 处理动态依赖与 GPU 利用大量驻留 warp 提高发射机会的方式。

## 例子与 CUDA 联系

`一次 load 尚未返回时，与该值无关的 add 可先执行，依赖 load 的 multiply 继续等待。`

CUDA 中也存在指令依赖和就绪调度。Warp 数、执行资源与内存延迟共同影响效率。

## 常见误区

流水线深度不等于单条指令性能，乱序也不能消除真实的数据依赖。

回到 [Day 1](../../01-GPU-Architecture/Day01/README.md) 或 [Day 2](../../01-GPU-Architecture/Day02/README.md)。
