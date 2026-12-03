# Day 17 · 研究问题

先写预测和可证伪的测量，再展开答案。

## Research Question 1 · 为什么同一线程多行输出能减少 B 的共享读取请求？

<details>
<summary>参考思路与答案</summary>

### Hints

跟踪一个 p 和相同 col。

### Reference Answer

同一个 B[p,col] 用于 R 个不同 row 的乘加，只在循环外层读一次。

### Further Discussion

实际指令与 bank 行为需要编译器和工具印证。

### Experiment Design

算 R=1/2/4 每次 p 的逻辑 shared load 数，保存同型号实际时延。

### Related Technologies

operand reuse、register tiling

</details>

## Research Question 2 · R 增加会让所有性能指标都改善吗？

<details>
<summary>参考思路与答案</summary>

### Hints

考虑寄存器、block 数和尾块。

### Reference Answer

不会。寄存器压力和共享需求可能上升，覆盖同样矩阵的 block 数降低，小矩阵并行度也可能降低。

### Further Discussion

大矩阵和不足一个 tile 的矩阵可暴露不同情况。

### Experiment Design

为三组 R 比较两个默认形状并加入低 M 条件。

### Related Technologies

occupancy、register pressure

</details>

## Research Question 3 · 如何检查每个输出有且只有一个 owner？

<details>
<summary>参考思路与答案</summary>

### Hints

用 ty、tx 和 blockIdx 推导坐标。

### Reference Answer

因为 block 行域互斥，tile 内各 ty 负责不同长度 R 的连续区间，tx 提供不同列。针对边界比较坐标计数与参考。

### Further Discussion

遗漏与重复都可能被单一值测试隐藏。

### Experiment Design

构造 33×17，使 M 与 N 各跨一次 block 边界，再跑 CPU 所有权测试。

### Related Technologies

grid mapping、boundary tests

</details>

## Research Question 4 · 怎样记录寄存器溢出证据？

<details>
<summary>参考思路与答案</summary>

### Hints

区分 ptxas 报告中的 used registers 和 spill。

### Reference Answer

在同一个目标 architecture 上编译，保存编译器报告，按 kernel 特化对照寄存器数及 spill loads/stores。

### Further Discussion

有 local memory 的线索应根据编译器和实际 profile 复核。

### Experiment Design

对 R=1/2/4 收集日志，检查同 shape 延迟是否与资源趋势一致。

### Related Technologies

ptxas、spill、local memory

</details>

## Research Question 5 · 如何分离分块几何与寄存器复用带来的影响？

<details>
<summary>参考思路与答案</summary>

### Hints

让输出 tile 形状固定再改变线程承担的工作。

### Reference Answer

设计额外对照，维持 tile 的 M/N/K 并调 block 线程布局，记录变化的共享及寄存器资源。

### Further Discussion

geometry、occupancy 与吞吐仍可能相互作用。

### Experiment Design

在 tile 为 16×16×8 时比较每线程 1 项和 2 项，记录所有变化参数。

### Related Technologies

control experiment、thread layout

</details>
