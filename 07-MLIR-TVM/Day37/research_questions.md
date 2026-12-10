# Day 37 · 研究题

先写下猜想，再展开参考思路。

## Research Question 1 · 为什么要求匹配形状而非只比元素数？

<details>
<summary>提示与参考思路</summary>

### Hints

考虑坐标含义。

### Reference Answer

逐项相加按相同坐标，逻辑网格必须匹配。

### Further Discussion

若需广播或重排，应显式表达。

### Experiment Design

对照 2×3 和 3×2。

### Related Technologies

Tensor type、Broadcast

</details>

## Research Question 2 · 一个模块为什么能同时有多种 dialect？

<details>
<summary>提示与参考思路</summary>

### Hints

把函数边界和算术用途区分开。

### Reference Answer

各 dialect 有稳定操作和约束，借 SSA 值与类型组合。

### Further Discussion

还可以跨层次表达循环、内存与设备。

### Experiment Design

标出示例中每个操作所属 dialect。

### Related Technologies

MLIR Dialect

</details>

## Research Question 3 · 什么时候用 dense 常量？

<details>
<summary>提示与参考思路</summary>

### Hints

考虑值何时已知。

### Reference Answer

编译时已知全部值时可内嵌常量。运行时参数则使用函数参数。

### Further Discussion

大型常量可能占据文件与编译资源。

### Experiment Design

将一侧常量改成参数，验证签名。

### Related Technologies

DenseElementsAttr

</details>

## Research Question 4 · 为什么需要独立的 verifier？

<details>
<summary>提示与参考思路</summary>

### Hints

前端检查有缺陷时还有谁验证 IR？

### Reference Answer

不同构建方式产生的模块都可检查同一套约束。

### Further Discussion

手工拼文本方便演示也更容易拼错。

### Experiment Design

修改返回类型后比较错误。

### Related Technologies

Verifier

</details>

## Research Question 5 · 何时把这条 addf 变成循环？

<details>
<summary>提示与参考思路</summary>

### Hints

考虑高层优化需要 shape。

### Reference Answer

先把算子和形状用于分析再选择 lowering 路径。

### Further Discussion

后端存储布局可能改变循环的索引。

### Experiment Design

画 2×3 的双层循环对照 addf。

### Related Technologies

Lowering、Iteration space

</details>
