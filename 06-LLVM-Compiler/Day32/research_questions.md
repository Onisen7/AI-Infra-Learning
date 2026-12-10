# Day 32 · 研究题

先写下猜想，再展开参考思路。

## Research Question 1 · 树遍历怎样保证每条指令的操作数存在？

<details>
<summary>提示与参考思路</summary>

### Hints

按先孩子后父的顺序。

### Reference Answer

每次生成孩子并返回 SSA 值，再把值填进父指令。

### Further Discussion

参数与常量可以直接作为操作数。

### Experiment Design

对另一棵树打印生成顺序。

### Related Technologies

SSA、postorder

</details>

## Research Question 2 · 为什么临时名需要唯一？

<details>
<summary>提示与参考思路</summary>

### Hints

想象多条指令同叫 v0。

### Reference Answer

局部 SSA 使用需要定位到唯一静态定义。

### Further Discussion

控制流会额外要求定义在相关路径可用。

### Experiment Design

改一处临时名产生重定义，检查验证信息。

### Related Technologies

Def-use、Verifier

</details>

## Research Question 3 · 验证器通过能否推出表达式结果？

<details>
<summary>提示与参考思路</summary>

### Hints

考虑写对类型但换成减法。

### Reference Answer

结构合法与求值语义是两件事。需要和参考结果比。

### Further Discussion

类型检查覆盖一类错误，差分测试补另一类。

### Experiment Design

手写两份都通过验证的 IR，对照结果。

### Related Technologies

Semantic equivalence

</details>

## Research Question 4 · 为什么一元取负可写成 0 减去 x？

<details>
<summary>提示与参考思路</summary>

### Hints

使用同一位宽的模运算。

### Reference Answer

两者在所定义的回绕规则下等价，包括最小负数。

### Further Discussion

引入无回绕标记会改变可用输入。

### Experiment Design

对边界 x 生成并确认验证，下一课执行对拍。

### Related Technologies

Integer arithmetic、LLVM sub

</details>

## Research Question 5 · 何时该用 IRBuilder 而非文本拼接？

<details>
<summary>提示与参考思路</summary>

### Hints

考虑增加类型和控制流之后。

### Reference Answer

结构化构建工具可减少手工拼写错误，文本方式便于初学逐行核对。

### Further Discussion

两者都可调用同一 LLVM 验证器。

### Experiment Design

改写一个小函数，对齐模块文本和测试。

### Related Technologies

llvmlite IRBuilder、LLVM tools

</details>
