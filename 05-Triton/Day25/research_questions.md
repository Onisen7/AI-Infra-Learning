# Day 25 · 研究问题

先写预测和可证伪的测量，再展开答案。

## Research Question 1 · 为什么浮点实现仍要用减最大值？

<details>
<summary>参考思路与答案</summary>

### Hints

考虑 exp 的有限浮点范围。

### Reference Answer

公式代数等价，但直接计算大 logits 的指数可能溢出。减 max 使指数输入≤0，并确保分母至少 1。

### Further Discussion

特别小的指数可能下溢，影响可舍入的极小概率。

### Experiment Design

在 Python 比较 [1000,1001,999] 的两种表达式。

### Related Technologies

overflow、softmax

</details>

## Research Question 2 · 为什么 padding 选负无穷？

<details>
<summary>参考思路与答案</summary>

### Hints

同时检查最大值和分母。

### Reference Answer

它在 max 中不抢占真实值，指数为 0，不向分母增加项。

### Further Discussion

全屏蔽行需事先定义算法行为。

### Experiment Design

为宽度 3 的全负行添加一个无效 lane，比较填 0 和填 -inf。

### Related Technologies

mask、neutral element

</details>

## Research Question 3 · 低精度误差到底来自哪里？

<details>
<summary>参考思路与答案</summary>

### Hints

把存储、运算和输出拆开。

### Reference Answer

输入先量化，核心指数及归约可能再舍入，结果写回时再次量化。用已量化 logits 产生参考可隔离计算误差。

### Further Discussion

还可比较未量化参考衡量输入损失。

### Experiment Design

随偏移与动态范围增加报告绝对误差、相对误差和概率和。

### Related Technologies

FP16、FP32

</details>

## Research Question 4 · 如何把超长行拆成几个 segment？

<details>
<summary>参考思路与答案</summary>

### Hints

先记录每组局部 max 与局部 exp sum。

### Reference Answer

先得到各组 maxᵢ 和 sumᵢ，再用全局 max m，将 sumᵢ 乘 exp(maxᵢ−m) 后相加。

### Further Discussion

随后还需权衡重新读取与保存中间数据。

### Experiment Design

CPU 按 512 项分段，和单次稳定 softmax 对拍。

### Related Technologies

online softmax、parallel reduction

</details>

## Research Question 5 · 更长行一定更适合扩大 BLOCK 吗？

<details>
<summary>参考思路与答案</summary>

### Hints

检查同一 program 的资源。

### Reference Answer

完整覆盖需要更大 block，有机会增加寄存器或 shared 用量。长行、小行数时可能必需拆分。

### Further Discussion

设备负载趋势应结合行数一起扫描。

### Experiment Design

固定总元素数改变 M、N，并对事件耗时和 resource 使用做比较。

### Related Technologies

occupancy、row tiling

</details>
