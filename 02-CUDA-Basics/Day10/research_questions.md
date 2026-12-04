# Day 10 · 开放性研究问题

先写出预测与实验条件，完成后再展开答案。

## Research Question 1 · 为什么 row-major 加法不能一律用 row*cols？

<details>
<summary>参考思路与答案</summary>

### Hints

画一行实际分配比逻辑列数多的存储。

### Reference Answer

padding 增大下一行起点的偏移。用 cols 会把上一行 padding 当作下一行开头。

### Further Discussion

把子矩阵的起始指针和父矩阵行跨距分开。

### Experiment Design

固定逻辑 2×3，分别测试 ld=3、4、5，检查第二行输出及哨兵。

### Related Technologies

Leading dimension、Tensor strides

</details>

## Research Question 2 · 颠倒 x 与 y，方阵测试为何可能漏错？

<details>
<summary>参考思路与答案</summary>

### Hints

检查 rows 和 cols 相等的条件。

### Reference Answer

边界判断可能仍然对称，但在矩形中无效。若值也对称，CPU 可见结果也更容易掩盖坐标差异。

### Further Discussion

设计不对称输入作为识别 row/col 的标记。

### Experiment Design

对照 2×17 和 17×2，按两轴不同公式初始化并验证全矩阵。

### Related Technologies

2D grid、Test oracles

</details>

## Research Question 3 · Block x=16 时一个 warp 怎么访问矩阵？

<details>
<summary>参考思路与答案</summary>

### Hints

x 变化最快，每行产生 16 个线程。

### Reference Answer

在完整块中一个 warp 覆盖两段不同的行。每段内部按列连续，跨行的对齐和物理 ld 仍会影响 sector 数。

### Further Discussion

保持总线程数，用 (32,4) 与 (16,8) 对照。

### Experiment Design

固定矩形和 ld，同时比较两种布局的 sectors 与时间。确认尾部效果。

### Related Technologies

Coalescing、Warp layout

</details>

## Research Question 4 · 如何检测超出逻辑宽度但仍落在合法分配中的写入？

<details>
<summary>参考思路与答案</summary>

### Hints

运行时的内存越界与用户的矩阵边界不同。

### Reference Answer

给行 padding 填哨兵，检查所有非逻辑位置未改变。只读回有效区域会遗漏这样的写坏。

### Further Discussion

在分配末端也放一个守卫。

### Experiment Design

用 CPU 模型验证正确实现，再改一处边界判断，观察哨兵检测能否定位。

### Related Technologies

Padding guards、Memory correctness

</details>

## Research Question 5 · 如何把本课索引改造成矩阵转置？

<details>
<summary>参考思路与答案</summary>

### Hints

交换的是逻辑坐标，还是物理跨距？

### Reference Answer

从输入 (row,col) 读，写输出 (col,row)，输出形状交换。仍要分别按各自 ld 计算下标。

### Further Discussion

比较转置的连续读、跨步写与 shared memory tiling。

### Experiment Design

先用 2×3 与 9×17 的 CPU 参考，其次检查 GPU 时尾块和输出行 padding。

### Related Technologies

Transpose、Shared memory tiling

</details>
