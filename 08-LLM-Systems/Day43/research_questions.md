# Day 43 · 研究题

先写下猜想，再展开参考思路。

## Research Question 1 · 查表后为何多一维？

<details>
<summary>提示与参考思路</summary>

### Hints

每个编号换成一个向量。

### Reference Answer

原有位置轴保留，每个位置增添特征轴。

### Further Discussion

这使不同位置参加相同投影。

### Experiment Design

手写 2×3 个编号的 4 维输出。

### Related Technologies

Embedding

</details>

## Research Question 2 · 转置怎样保持底层存储？

<details>
<summary>提示与参考思路</summary>

### Hints

只改轴和每轴步长。

### Reference Answer

视图改变索引映射，可以重用同一内存。

### Further Discussion

后续算子可能希望输入连续。

### Experiment Design

交换前两轴并比较 data_ptr 和 stride。

### Related Technologies

Tensor view

</details>

## Research Question 3 · 怎样确定线性层的权重方向？

<details>
<summary>提示与参考思路</summary>

### Hints

计算输出一个特征所需的输入数。

### Reference Answer

PyTorch linear 的权重按输出特征、输入特征排列。

### Further Discussion

可以用手算一行权重定位方向错误。

### Experiment Design

用非方形权重检查输出。

### Related Technologies

Linear

</details>

## Research Question 4 · 为什么不能随意合并批次和时间轴？

<details>
<summary>提示与参考思路</summary>

### Hints

看看接下来的依赖属于哪条序列。

### Reference Answer

逐位置线性层可以临时合并，attention 仍要区分序列。

### Further Discussion

重新分形状要匹配原坐标。

### Experiment Design

对一个非连续视图跟踪 reshape 的顺序。

### Related Technologies

Batch、Reshape

</details>

## Research Question 5 · 如何区分数学正确与布局成本？

<details>
<summary>提示与参考思路</summary>

### Hints

分别比较数值与复制。

### Reference Answer

先检查语义，再记录内存布局转换。

### Further Discussion

相同数值可能来自原地视图或副本。

### Experiment Design

对照 transpose 与 transpose 后的 contiguous。

### Related Technologies

Memory layout

</details>
