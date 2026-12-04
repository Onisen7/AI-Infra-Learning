# Day 24 · 研究问题

先写预测和可证伪的测量，再展开答案。

## Research Question 1 · 为什么常量行去均值后应该全为零？

<details>
<summary>参考思路与答案</summary>

### Hints

所有有效元素和均值相同。

### Reference Answer

输入全是 a 时 sum=W·a，mean=a，每项减 a。

### Further Discussion

FP32 大规模或不可准确表示值可能有舍入误差。

### Experiment Design

测试宽度 1、33、513 的同一常量，用容差验证。

### Related Technologies

row centering、floating point

</details>

## Research Question 2 · 掩码对求和、均值计算和写回各有什么影响？

<details>
<summary>参考思路与答案</summary>

### Hints

分别找加法单位元和有效计数。

### Reference Answer

求和用 0 填无效；分母只能是真宽度；写回掩码保护逻辑范围外的 guard。

### Further Discussion

把 padding 误计入分母会改变所有输出。

### Experiment Design

用 [1,4,7] 与额外的 0 手算两种错误与正确结果。

### Related Technologies

neutral element、predication

</details>

## Research Question 3 · Triton 的一行一个 program 何时可能不足？

<details>
<summary>参考思路与答案</summary>

### Hints

考虑极宽的行和极少的行。

### Reference Answer

极宽使 program 资源升高，行数少时总 program 数过低。可拆 K 维并归并 partial。

### Further Discussion

相比单 kernel 会有阶段开销。

### Experiment Design

固定总元素数扫描多行短宽与少行长宽，记录设备时间。

### Related Technologies

parallel reduction、occupancy

</details>

## Research Question 4 · 如何分析单 kernel 与二步对照的性能差异？

<details>
<summary>参考思路与答案</summary>

### Hints

关注 launch、均值缓冲和带宽。

### Reference Answer

Triton 一次提交并保留标量中间量。PyTorch 两步另保存均值。改变行宽后要结合资源、输入流量和设备时间。

### Further Discussion

融合收益也可用 profiler 时间线检验。

### Experiment Design

记录两组 device events 与 profiler kernel 次数。

### Related Technologies

operator fusion、launch overhead

</details>

## Research Question 5 · 如何验证跨精度归约的误差？

<details>
<summary>参考思路与答案</summary>

### Hints

使用 FP64 oracle 与难测输入。

### Reference Answer

构造高动态范围及相消例子，记录每项绝对与相对误差，并声明可接受范围。

### Further Discussion

一个通过的均匀输入套件无法保证所有动态范围。

### Experiment Design

对相同 shape 对照三种数据分布及 dtype。

### Related Technologies

numerics、accumulation precision

</details>
