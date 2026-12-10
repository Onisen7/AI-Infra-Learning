# Day 34 · 研究题

先写下猜想，再展开参考思路。

## Research Question 1 · 为什么两个分支不能在 join 直接共用一个局部变量？

<details>
<summary>提示与参考思路</summary>

### Hints

考虑任一路径单独执行。

### Reference Answer

某一路定义的 SSA 值在另一条路上不可用。phi 为两条进入边各指定来源。

### Further Discussion

这使编译器可按 def-use 追踪值。

### Experiment Design

删去 phi，用一侧值直接返回并验证。

### Related Technologies

SSA、Dominance

</details>

## Research Question 2 · phi 的文本项顺序会决定取第几项吗？

<details>
<summary>提示与参考思路</summary>

### Hints

找出用于选择的信息。

### Reference Answer

运行时按实际前驱标签匹配。调整列表顺序仍可保持语义。

### Further Discussion

标签与值的配对错了可能触发结构检查或改变结果。

### Experiment Design

换两个完整输入对的顺序，重跑测试。

### Related Technologies

Phi node

</details>

## Research Question 3 · 有符号比较为什么重要？

<details>
<summary>提示与参考思路</summary>

### Hints

负数的符号位也是最高位。

### Reference Answer

unsigned 会把某些负输入看成很大的整数，导致落到另一条路径。

### Further Discussion

add 本身没有 signed 或 unsigned 的两个指令名。

### Experiment Design

仅替换 slt 为 ult，记录负数和零输出。

### Related Technologies

icmp、Two’s complement

</details>

## Research Question 4 · 嵌套条件如何判断真正的前驱？

<details>
<summary>提示与参考思路</summary>

### Hints

沿箭头查进入合并块的最后一步。

### Reference Answer

使用最后实际发出跳转的块。内层创建新块后需更新记录。

### Further Discussion

这是从源语法到控制流时常见的出错点。

### Experiment Design

画一个 if 套 if，标出四条跳转路径。

### Related Technologies

CFG、Control-flow lowering

</details>

## Research Question 5 · 怎样把每条路径都执行到？

<details>
<summary>提示与参考思路</summary>

### Hints

准备跨越边界的输入。

### Reference Answer

对 x<0 至少测负数、零、正数，再测两端极值。

### Further Discussion

覆盖路径与覆盖数值边界能发现不同问题。

### Experiment Design

分别修改比较和某个分支的常量，观察哪个测试失败。

### Related Technologies

Branch coverage

</details>
