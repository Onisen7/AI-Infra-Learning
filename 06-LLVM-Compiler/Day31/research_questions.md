# Day 31 · 研究题

先写下猜想，再展开参考思路。

## Research Question 1 · 同一棵树何时算出不同结果？

<details>
<summary>提示与参考思路</summary>

### Hints

改变绑定表。

### Reference Answer

名字的值由环境提供。树的结构固定仍可得到不同数值。

### Further Discussion

不同名字还可以映射到同一值。

### Experiment Design

用 x=3 和 x=-3 对拍。

### Related Technologies

Environment、AST

</details>

## Research Question 2 · 何时该拒绝缺失名字？

<details>
<summary>提示与参考思路</summary>

### Hints

想一想默认 0 会掩盖什么。

### Reference Answer

当前语义在访问节点时明确报错，能定位需要补的绑定。

### Further Discussion

静态编译可以在生成 IR 前验证所有名字。

### Experiment Design

分别测试缺 x、缺 y 与重复绑定。

### Related Technologies

Symbol table

</details>

## Research Question 3 · 为何固定宽度可能出现符号改变？

<details>
<summary>提示与参考思路</summary>

### Hints

用 4 位先算一个例子。

### Reference Answer

超过最大正数后，高位解释改变，低位仍按模运算保存。

### Further Discussion

不同语言对溢出允许位置的定义各异。

### Experiment Design

比较 Python 的 7+1 与四位低位结果。

### Related Technologies

Two’s complement、Wraparound

</details>

## Research Question 4 · 把常量提前求值时，要保留什么规则？

<details>
<summary>提示与参考思路</summary>

### Hints

让编译期运算与解释器使用同一位宽。

### Reference Answer

同一运算在两处都按固定宽度处理，边界结果才能相符。

### Further Discussion

如果用了不同溢出标记，等价范围还会改变。

### Experiment Design

试常量最大值+1，用手算和运行结果对拍。

### Related Technologies

Constant folding

</details>

## Research Question 5 · 如何得到独立的正确性证据？

<details>
<summary>提示与参考思路</summary>

### Hints

不要用同一份生成代码得出参考。

### Reference Answer

结构、解释器、LLVM 验证和实际执行都检查不同属性。

### Further Discussion

错误语义也可用独立测试约束。

### Experiment Design

为三棵树生成边界输入，记录预期和值。

### Related Technologies

Differential testing

</details>
