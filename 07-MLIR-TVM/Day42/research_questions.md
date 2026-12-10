# Day 42 · 研究题

先写下猜想，再展开参考思路。

## Research Question 1 · 在哪里检查偏置长度？

<details>
<summary>提示与参考思路</summary>

### Hints

找最早同时持有两份形状的阶段。

### Reference Answer

前端可以直接诊断列数不匹配。

### Further Discussion

底层验证仍覆盖生成器自己的错误。

### Experiment Design

传 2×3 和长度 2，记录第一处报错。

### Related Technologies

Shape checking

</details>

## Research Question 2 · 什么数据能抓住漏加 ReLU？

<details>
<summary>提示与参考思路</summary>

### Hints

比较负数和正数。

### Reference Answer

负输出经过 ReLU 后变零，输入集中为正会掩盖遗漏。

### Further Discussion

加入零附近也可测误差。

### Experiment Design

用 -1、0、1 作激活前值。

### Related Technologies

Numerical checks

</details>

## Research Question 3 · 分块和融合各改什么？

<details>
<summary>提示与参考思路</summary>

### Hints

先看循环，再看中间张量。

### Reference Answer

分块改迭代分组，融合有机会省掉物化。

### Further Discussion

两种操作可组合。

### Experiment Design

对同一例画两版数据流。

### Related Technologies

Schedule、Fusion

</details>

## Research Question 4 · 怎样保存能够复现的证据？

<details>
<summary>提示与参考思路</summary>

### Hints

别人需要哪些版本与输入？

### Reference Answer

保存输入、IR、工具版本、真实命令和输出。

### Further Discussion

失败时多留一个中间阶段。

### Experiment Design

挑新形状记录并从空目录重跑。

### Related Technologies

Reproducibility

</details>

## Research Question 5 · 增加转置需要先定义什么？

<details>
<summary>提示与参考思路</summary>

### Hints

明确坐标对应关系。

### Reference Answer

区分输入输出类型、交换两轴，并给独立参考。

### Further Discussion

形状为方阵时额外测试非对称数据。

### Experiment Design

用 2×3 准备源、期望与边界。

### Related Technologies

Tensor compiler

</details>
