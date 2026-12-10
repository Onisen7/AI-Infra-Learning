# Day 36 · 研究题

先写下猜想，再展开参考思路。

## Research Question 1 · 为什么 shape 不能从展平序列唯一恢复？

<details>
<summary>提示与参考思路</summary>

### Hints

考虑 6 的因数。

### Reference Answer

一维长度只给元素总数，多种维度组合可产生它。

### Further Discussion

需要单独保存排名或形状。

### Experiment Design

给相同 12 项写出三种合法形状。

### Related Technologies

Tensor shape

</details>

## Research Question 2 · 在哪里拒绝不规则行比较合适？

<details>
<summary>提示与参考思路</summary>

### Hints

找得到所有行长的第一个阶段。

### Reference Answer

解析张量构造时即可检查，并给出行位置。

### Further Discussion

需要支持 ragged tensor 时应使用有不同规则的类型。

### Experiment Design

构造多个不规则例子，核对首个报错行。

### Related Technologies

Rectangular tensor、Diagnostics

</details>

## Research Question 3 · 改变布局会改变 shape 吗？

<details>
<summary>提示与参考思路</summary>

### Hints

比较同一个逻辑索引下的物理位置。

### Reference Answer

布局决定如何放置逻辑元素，shape 只描述维度。

### Further Discussion

一般 view 还需要 stride。

### Experiment Design

在 2×3 上写出行主序和列主序的偏移。

### Related Technologies

Layout、Stride

</details>

## Research Question 4 · 为什么编译器希望保留张量级别的信息？

<details>
<summary>提示与参考思路</summary>

### Hints

看操作之间共用的形状或循环。

### Reference Answer

它能检查形状合法性，也能帮助融合和重排尚未展开的操作。

### Further Discussion

太早降为地址会让恢复信息变难。

### Experiment Design

把 2×3 加法写成张量式及双循环并比较。

### Related Technologies

MLIR、Lowering

</details>

## Research Question 5 · 如何扩展到三维字面量？

<details>
<summary>提示与参考思路</summary>

### Hints

为每层重复形状检查。

### Reference Answer

递归计算子张量形状，每层所有子形状一致，再在前面添加本层长度。

### Further Discussion

接受空维时要明确能推断多少信息。

### Experiment Design

测试 (2,2,3)、不规则深度和空数组。

### Related Technologies

Rank、Shape inference

</details>
