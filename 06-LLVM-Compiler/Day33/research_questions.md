# Day 33 · 研究题

先写下猜想，再展开参考思路。

## Research Question 1 · 为什么优化前后要运行相同输入？

<details>
<summary>提示与参考思路</summary>

### Hints

同时改变两个变量难以归因。

### Reference Answer

使用同一 AST、绑定和数值规则，使对比能锁定变换结果。

### Further Discussion

再加一份独立参考可以发现两份 IR 共同出错。

### Experiment Design

对同一 IR 执行正负两个参数。

### Related Technologies

Differential testing

</details>

## Research Question 2 · 验证器能捕获怎样的错误？

<details>
<summary>提示与参考思路</summary>

### Hints

给 ret 一个不匹配的类型。

### Reference Answer

验证器实现 IR 的结构约束，解析器也会拒绝非法文本。

### Further Discussion

完全合法的指令也可能表达错误算法。

### Experiment Design

对比错类型与错常量，分别记录阶段。

### Related Technologies

Verifier、Type system

</details>

## Research Question 3 · 保留变量会妨碍所有优化吗？

<details>
<summary>提示与参考思路</summary>

### Hints

考虑 x+0。

### Reference Answer

即便 x 未知，仍可做语义保持的化简。以实际 pass 输出为准。

### Further Discussion

溢出和浮点规则会限制某些恒等式。

### Experiment Design

运行 x+0 和 x*4，观察变换。

### Related Technologies

InstCombine

</details>

## Research Question 4 · 为什么不能直接拿解释器耗时与首次 JIT 比？

<details>
<summary>提示与参考思路</summary>

### Hints

先画出两个时间区间。

### Reference Answer

解释器运行与首次 JIT 编译所含工作不同。分别保存生成、首次编译和重复执行证据。

### Further Discussion

对非常短的函数还可能被调用框架主导。

### Experiment Design

固定输入进行预热与多次调用。

### Related Technologies

JIT、Timing

</details>

## Research Question 5 · 栈上运行的本机函数如何与 Python 约定参数？

<details>
<summary>提示与参考思路</summary>

### Hints

一致的函数签名保证读取正确宽度。

### Reference Answer

本课限制为 i64 参数和返回值，并在调用前检查类型与数量。

### Further Discussion

更多类型还需要平台 ABI 约定。

### Experiment Design

传负数及极值，核对边界结果。

### Related Technologies

ABI、ctypes

</details>
