# Day 35 · 研究题

先写下猜想，再展开参考思路。

## Research Question 1 · 如何找出第一次产生错误的阶段？

<details>
<summary>提示与参考思路</summary>

### Hints

从输入走到输出，给每层准备观测值。

### Reference Answer

先验证 token 和 AST，然后查 IR 结构，最后对拍执行。

### Further Discussion

越早定位越少受后续阶段影响。

### Experiment Design

分别改一处词法、树和 IR 并定位。

### Related Technologies

Compiler diagnostics

</details>

## Research Question 2 · 条件式只取执行到的分支有什么意义？

<details>
<summary>提示与参考思路</summary>

### Hints

想想连接到 join 的哪一条边。

### Reference Answer

只有选中路径贡献返回值。两条路径都要能生成合法代码。

### Further Discussion

当前语法纯计算，更多语言还会涉及副作用。

### Experiment Design

交换条件并测试两分支；只比较真实输出。

### Related Technologies

Control flow

</details>

## Research Question 3 · 为什么零是必测位置？

<details>
<summary>提示与参考思路</summary>

### Hints

把 < 与 <= 对比。

### Reference Answer

零是两者判断不同的点，可识别比较符号错用。

### Further Discussion

边界还覆盖位宽极值。

### Experiment Design

对 x-1 测 x=0、1、2。

### Related Technologies

Boundary testing

</details>

## Research Question 4 · 复用多个模块时应该固定哪些规则？

<details>
<summary>提示与参考思路</summary>

### Hints

沿数值、名字和错误契约检查。

### Reference Answer

解析、解释和执行要共同使用输入范围和位宽定义，错误各在适当阶段报告。

### Further Discussion

这样容易对每层分别做回归测试。

### Experiment Design

把同一表达式交给原工具及新入口。

### Related Technologies

Compiler phases

</details>

## Research Question 5 · 为什么要从 LLVM 走向 MLIR？

<details>
<summary>提示与参考思路</summary>

### Hints

看看当前 IR 里能否直接读到矩阵形状。

### Reference Answer

更高层的表示可保留形状、算子结构和循环边界，让相关转换更自然。

### Further Discussion

低层 IR 仍承担后端接口。

### Experiment Design

同一二维乘加分别画成张量算子和循环。

### Related Technologies

MLIR、Lowering

</details>
