# Day 29 · 研究题

先写下猜想，再展开参考思路。

## Research Question 1 · 为什么名字要一直读到第一个非法于该名字的字符？

<details>
<summary>提示与参考思路</summary>

### Hints

试试 tile_2。

### Reference Answer

扫描要一次识别最长合法前缀，边界留给后续 token。

### Further Discussion

词法规则有冲突时还需要明确优先规则。

### Experiment Design

用 x、x1、x_1 紧接 +，比较 token 范围。

### Related Technologies

Maximal Munch、Lexer

</details>

## Research Question 2 · 空白对于程序还有用吗？

<details>
<summary>提示与参考思路</summary>

### Hints

区分分隔与诊断。

### Reference Answer

空格能把两个名字分开，换行和空格也改变报错位置。

### Further Discussion

缩进敏感语言可把部分空白转换为语法信息。

### Experiment Design

对 x+y 和 x + y 对照类别和范围。

### Related Technologies

Source Span、Whitespace

</details>

## Research Question 3 · 为什么 EOF 是零长度？

<details>
<summary>提示与参考思路</summary>

### Hints

想象只输入空字符串。

### Reference Answer

EOF 是消费者识别结束的标记，它没有对应的源字符。

### Further Discussion

它让语法层容易区分缺少操作数和正常结尾。

### Experiment Design

对空串与带尾部空格的输入比较 EOF 位置。

### Related Technologies

End-of-file、Parser

</details>

## Research Question 4 · 什么时候应在词法层拒绝输入？

<details>
<summary>提示与参考思路</summary>

### Hints

比较 @ 和缺右括号。

### Reference Answer

非法字符由词法层定位，合法 token 的非法排列由语法层定位。

### Further Discussion

规则变动会移动两个层次的责任边界。

### Experiment Design

对 2@3 和 (2+3 分别记录扫描状态。

### Related Technologies

Diagnostics、Syntax

</details>

## Research Question 5 · 扫描字符数相同，构造 token 的成本会相同吗？

<details>
<summary>提示与参考思路</summary>

### Hints

考虑对象数以及整数长度。

### Reference Answer

扫描都遍历输入，但 token 分配和切片数量可能不同。

### Further Discussion

单次结果可能受 Python 版本和缓存影响。

### Experiment Design

等长度输入修改数字长度与符号数，记录七轮计时和 token 计数。

### Related Technologies

Python allocation、Benchmark

</details>
