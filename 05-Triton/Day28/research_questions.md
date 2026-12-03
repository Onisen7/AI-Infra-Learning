# Day 28 · 研究问题

先写预测和可证伪的测量，再展开答案。

## Research Question 1 · 给跨实现的比较设哪些前置条件？

<details>
<summary>参考思路与答案</summary>

### Hints

筛选同语义和同环境的输出。

### Reference Answer

相同输入、算术、dtype、参考结果、设备与时间范围。各程序单独保存版本和简要启动配置。

### Further Discussion

不同真实 CUDA block 配置允许存在，但需要披露。

### Experiment Design

在两个 shape 先跑验收，再从同一 GPU 取原始结果。

### Related Technologies

reproducibility、kernel contract

</details>

## Research Question 2 · 怎样判断融合收益是否主要来自减少提交？

<details>
<summary>参考思路与答案</summary>

### Hints

比较小 N、大 N 和 kernel 时间线。

### Reference Answer

小 N 时每项工作量很少，提交与 launch 的成本相对高。大 N 时也要验证实际读取与写回。

### Further Discussion

比较 host wall 与 device events 可帮助识别不同窗口。

### Experiment Design

保留该输入的一次 profiler 和两次正常计时。

### Related Technologies

launch overhead、performance attribution

</details>

## Research Question 3 · 为什么代码证明的逻辑请求量和工具统计不同？

<details>
<summary>参考思路与答案</summary>

### Hints

区分源代码每项读写和实际内存传输。

### Reference Answer

缓存、相邻 lane 请求合并及访问粒度影响实际事务。比较应指明内存层、指标和区间。

### Further Discussion

不同平台工具可能用不同计数单位。

### Experiment Design

同 shape 记录请求预测、L2 流量和 DRAM bytes。

### Related Technologies

cache、coalescing

</details>

## Research Question 4 · 为什么总保留多次实验而不只留最快的一次？

<details>
<summary>参考思路与答案</summary>

### Hints

考虑测量噪声以及选择偏差。

### Reference Answer

多个样本可呈现波动和统计口径，单次最佳让运行条件与噪声共同影响结论。

### Further Discussion

中位数需保留原始记录才可独立复算。

### Experiment Design

至少两次独立运行，比较中位数与两个版本的差。

### Related Technologies

benchmark reproducibility

</details>

## Research Question 5 · 怎样从本阶段过渡到 IR 研究？

<details>
<summary>参考思路与答案</summary>

### Hints

找出高级表达式的单个操作、类型和依赖。

### Reference Answer

从 affine–ReLU 识别乘法、加法、最大值及形状约束，描述哪些重写需保持数值。

### Further Discussion

编译器 IR 可以单独验证变换在类型与语义上的合法性。

### Experiment Design

把 CPU 模型的每步表达成简单 SSA，保留边界和测试。

### Related Technologies

SSA、lowering、LLVM IR

</details>
