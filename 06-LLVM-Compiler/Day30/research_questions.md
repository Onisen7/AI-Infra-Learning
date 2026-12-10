# Day 30 · 研究题

先写下猜想，再展开参考思路。

## Research Question 1 · 同样的数字能形成两棵不同的树吗？

<details>
<summary>提示与参考思路</summary>

### Hints

交换括号位置。

### Reference Answer

根与子树取决于结构规则，数字序列相同仍可能不同。

### Further Discussion

若只记录 token 列表，求值者还要重新决定分组。

### Experiment Design

分别画两棵树并对照前缀输出。

### Related Technologies

AST、Precedence

</details>

## Research Question 2 · 连写减法为何需要指定方向？

<details>
<summary>提示与参考思路</summary>

### Hints

比较两组括号。

### Reference Answer

减法不可结合，两种树可能得到不同结果。左循环明确规定先组合已经看到的左侧。

### Further Discussion

某些语言的赋值或幂另有方向。

### Experiment Design

用 9-3-2 验证树形，再写出右结合结果。

### Related Technologies

Associativity

</details>

## Research Question 3 · 括号能否作为一个普通操作数？

<details>
<summary>提示与参考思路</summary>

### Hints

观察外层乘法拿到什么。

### Reference Answer

括号内完整表达式返回为一个子树，外层继续消费后续符号。

### Further Discussion

这样的递归可用于处理嵌套调用。

### Experiment Design

追踪 ((2+3)*4) 的括号和游标。

### Related Technologies

Recursive descent

</details>

## Research Question 4 · 为什么成功返回后还检查 EOF？

<details>
<summary>提示与参考思路</summary>

### Hints

考虑 2 3。

### Reference Answer

前缀 2 可以形成树，检查 EOF 可以证明全输入都用过。

### Further Discussion

交互式解释器可另外支持表达式列表。

### Experiment Design

比较 2、2 3、2 + 的错误位置。

### Related Technologies

Full-input parsing

</details>

## Research Question 5 · 怎样扩展一个新运算符？

<details>
<summary>提示与参考思路</summary>

### Hints

先决定它的优先级和结合方向。

### Reference Answer

将规则加进对应层或新层，加上它与已有符号混用的测试。

### Further Discussion

动态运算符更适合查优先级表。

### Experiment Design

设计 ^ 的右结合测试，再比较源码改动。

### Related Technologies

Precedence climbing

</details>
