# Day 38 · 研究题

先写下猜想，再展开参考思路。

## Research Question 1 · 新增轴如何影响偏置坐标？

<details>
<summary>提示与参考思路</summary>

### Hints

把输出坐标中新增轴删掉。

### Reference Answer

删行轴后只剩列坐标，偏置按列复用。

### Further Discussion

新增多个轴时仍按剩余轴顺序映射。

### Experiment Design

在 3×2 矩阵加 [10,20] 手写索引。

### Related Technologies

Broadcast、Axis

</details>

## Research Question 2 · 为何有些错误在 Python 就能发现？

<details>
<summary>提示与参考思路</summary>

### Hints

检查输入大小是否已知。

### Reference Answer

前端持有矩阵宽度和偏置长度，可以先给更贴近用户的提示。

### Further Discussion

独立 MLIR 验证仍能检查生成器错误。

### Experiment Design

修改宽度与 dimensions，比较错误阶段。

### Related Technologies

Compiler diagnostics

</details>

## Research Question 3 · 方阵能暴露轴选错吗？

<details>
<summary>提示与参考思路</summary>

### Hints

两边形状可能同样合法。

### Reference Answer

方阵长宽相等时，错轴仍可通过验证，但计算结果可能不同。

### Further Discussion

用矩形和非均匀偏置增加覆盖。

### Experiment Design

准备 2×2 和 2×3 两组反例。

### Related Technologies

Shape checks、Reference

</details>

## Research Question 4 · 广播与复制有什么区别？

<details>
<summary>提示与参考思路</summary>

### Hints

画逻辑图再看物理内存。

### Reference Answer

广播播出更多逻辑位置，物理实现可重复读同一值或构造临时结果。

### Further Discussion

后续是否融合影响内存流量。

### Experiment Design

标注两种实现逻辑访问数和临时空间。

### Related Technologies

Materialization

</details>

## Research Question 5 · 真实 f32 结果为什么需要舍入？

<details>
<summary>提示与参考思路</summary>

### Hints

整数刚过 2^24 的间隔。

### Reference Answer

这附近 f32 无法逐一表示所有整数，算术要遵循目标精度。

### Further Discussion

参考可用目标类型明确再舍入。

### Experiment Design

比较 16777216+1 和 +2。

### Related Technologies

FP32、Numerics

</details>
