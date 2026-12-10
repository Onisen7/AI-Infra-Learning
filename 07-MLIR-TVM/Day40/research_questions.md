# Day 40 · 研究题

先写下猜想，再展开参考思路。

## Research Question 1 · 模块结构正确还能在哪一步出错？

<details>
<summary>提示与参考思路</summary>

### Hints

想想签名和真实数值。

### Reference Answer

加载、输入类型与 ABI、设备实际执行或输出语义都可能出错。

### Further Discussion

用独立参考把这些错误变成可观察差异。

### Experiment Design

分别传错形状和检查正确形状的错值。

### Related Technologies

Runtime、Verifier

</details>

## Research Question 2 · 为何对拍还检查输入？

<details>
<summary>提示与参考思路</summary>

### Hints

回想 Day 39 的缓冲区复用。

### Reference Answer

调用方通常需要知道谁拥有并能修改输入。检查可捕获意外写回。

### Further Discussion

触及底层缓冲区的实现需要清晰契约。

### Experiment Design

对同一数组连续调用，并比较原输入。

### Related Technologies

Ownership、Aliasing

</details>

## Research Question 3 · 为什么某些整数相加在 f32 里少一？

<details>
<summary>提示与参考思路</summary>

### Hints

比较大数附近可表示数的间隔。

### Reference Answer

在 2^24 处数值间隔增大，结果按舍入规则映射到可表示的值。

### Further Discussion

不同 dtype 有不同阈值。

### Experiment Design

比较 2^24+1 与 +2 和 FP64 结果。

### Related Technologies

Floating point

</details>

## Research Question 4 · 能拿一次完整命令时间评价算子速度吗？

<details>
<summary>提示与参考思路</summary>

### Hints

这条命令先完成了哪些准备步骤？

### Reference Answer

它含启动、编译、加载和调用。稳态实验需复用模块并明确计时边界。

### Further Discussion

主机可见结果和设备内部时间也不同。

### Experiment Design

保存首次与预热后的重复结果。

### Related Technologies

Cold start、Steady state

</details>

## Research Question 5 · 在哪一层观察布局会更有效？

<details>
<summary>提示与参考思路</summary>

### Hints

比较高层 tensor 与底层索引。

### Reference Answer

高层形状便于检查语义，低层可看实际地址、循环和复用。

### Further Discussion

结合两个层次才可解释结构和性能。

### Experiment Design

对照 Day 39 IR 和今天输出，标注对应关系。

### Related Technologies

MLIR、Lowering

</details>
