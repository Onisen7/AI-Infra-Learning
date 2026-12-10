# Day 44 · 研究题

先写下猜想，再展开参考思路。

## Research Question 1 · 为何 mask 放在 softmax 前？

<details>
<summary>提示与参考思路</summary>

### Hints

把可能性排除在归一化外。

### Reference Answer

被屏蔽分数的指数为零，剩余概率重新分配。

### Further Discussion

先归一化后直接置零会改变行和。

### Experiment Design

对分数 [0,0] 比较两种顺序。

### Related Technologies

Causal mask、Softmax

</details>

## Research Question 2 · 为何除以 sqrt(D)？

<details>
<summary>提示与参考思路</summary>

### Hints

考虑点积由多少项累加。

### Reference Answer

在若干独立近似条件下，缩放控制打分量级。

### Further Discussion

真实模型的分布需要观察。

### Experiment Design

用多个维度记录分数方差。

### Related Technologies

Scaled dot product

</details>

## Research Question 3 · 为什么 V 的宽度可以不同？

<details>
<summary>提示与参考思路</summary>

### Hints

它由分配出的权重组合。

### Reference Answer

键维确定可加权的行数，V 的列数决定输出特征数。

### Further Discussion

工程化多头中常选择同宽。

### Experiment Design

把 V 从两列改成一列。

### Related Technologies

Attention shapes

</details>

## Research Question 4 · 因果 mask 有哪些边界？

<details>
<summary>提示与参考思路</summary>

### Hints

首个和最后一个查询。

### Reference Answer

首个只看自身，最后一个能看当前序列及所有之前位置。

### Further Discussion

padding 可引入另一层约束。

### Experiment Design

画长度 3 的下三角可见性。

### Related Technologies

Autoregressive modeling

</details>

## Research Question 5 · 怎样验证掩码的方向？

<details>
<summary>提示与参考思路</summary>

### Hints

构造一个强烈的未来键。

### Reference Answer

改变未来 V 后检查早期查询输出。因果正确时早期值不受影响。

### Further Discussion

用非对称输入更容易定位错误。

### Experiment Design

更改第二行 V，重新对拍第一行。

### Related Technologies

Differential check

</details>
