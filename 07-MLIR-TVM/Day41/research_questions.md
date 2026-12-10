# Day 41 · 研究题

先写下猜想，再展开参考思路。

## Research Question 1 · 5 列为何分成 2 组？

<details>
<summary>提示与参考思路</summary>

### Hints

用 4 个位置覆盖每组。

### Reference Answer

向上取整得到两个外层迭代，剩余槽位需检查。

### Further Discussion

这与 CUDA grid 覆盖类似。

### Experiment Design

为 17 列、tile 8 手写范围。

### Related Technologies

Loop split、Predicate

</details>

## Research Question 2 · 分块改变算术吗？

<details>
<summary>提示与参考思路</summary>

### Hints

跟踪同一 (i,j)。

### Reference Answer

语义仍是同一矩阵项加同一偏置，映射改变的是访问与调度。

### Further Discussion

有归约时需注意累计顺序。

### Experiment Design

用相同输入对拍两种模块。

### Related Technologies

Schedule、TensorIR

</details>

## Research Question 3 · 为什么小 kernel 计时可能受调用成本影响？

<details>
<summary>提示与参考思路</summary>

### Hints

一次函数调用跨语言。

### Reference Answer

Python 调用开销相对小工作量可能较高。

### Further Discussion

进一步用原生计时接口对照。

### Experiment Design

保持 shape，比较批量运行与单次调用的方差。

### Related Technologies

Timing、FFI

</details>

## Research Question 4 · 分块后向量化要看哪些条件？

<details>
<summary>提示与参考思路</summary>

### Hints

观察连续轴和最后一组。

### Reference Answer

连续且适合向量宽度的访问更容易向量化，尾部需 mask 或标量回退。

### Further Discussion

编译器生成代码还受目标架构影响。

### Experiment Design

比较列宽 31、32 和 33。

### Related Technologies

Vectorization

</details>

## Research Question 5 · 选一个全局参数要哪些证据？

<details>
<summary>提示与参考思路</summary>

### Hints

跟踪不同 shape 的出现频率。

### Reference Answer

应覆盖代表性形状和计时条件，按工作负载综合。

### Further Discussion

对不常见的尺寸保留回退。

### Experiment Design

给两个 shape 设置比例，比较候选的加权时间。

### Related Technologies

Autotuning、Workload

</details>
