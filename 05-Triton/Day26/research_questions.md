# Day 26 · 研究问题

先写预测和可证伪的测量，再展开答案。

## Research Question 1 · 为什么一个融合 kernel 可以减少两组 global 读写？

<details>
<summary>参考思路与答案</summary>

### Hints

把每个点的中间结果图画出来。

### Reference Answer

分离的两个中间数组都需写回和被读取。合并可在 program 的临时值中直接转交。

### Further Discussion

编译器如出现 spill 仍可能引入额外访问。

### Experiment Design

分别推导 N=257 的请求量，并对照实际数据。

### Related Technologies

operator fusion、materialization

</details>

## Research Question 2 · 融合对 FMA 舍入有什么潜在影响？

<details>
<summary>参考思路与答案</summary>

### Hints

比较一次舍入与两次舍入。

### Reference Answer

合并乘加或变换顺序可能让舍入少一次。独立 kernel 的中间 dtype 写回形成明确舍入边界。

### Further Discussion

精确样例验证语义，通用输入还需容差。

### Experiment Design

对两种系数各设计临界 ReLU 阈值数据并与双精度对拍。

### Related Technologies

FMA、rounding

</details>

## Research Question 3 · 为什么小 N 上也可能看到收益？

<details>
<summary>参考思路与答案</summary>

### Hints

访问数据很少时还剩下什么成本？

### Reference Answer

若执行时间很短，省两次提交和设备启动可能显著影响总时间。

### Further Discussion

设备事件与 host 墙钟可能给不同的解释范围。

### Experiment Design

比较小 N 及大 N，并捕获实际提交时间线。

### Related Technologies

launch latency、Nsight Systems

</details>

## Research Question 4 · 测得收益大于或小于 3 倍合理吗？

<details>
<summary>参考思路与答案</summary>

### Hints

3 是源代码读写的比率。

### Reference Answer

可能出现。实际时间还受 cache、提交、吞吐、编译和资源影响。

### Further Discussion

比较两条主要假设时分别取设备时间和 bytes。

### Experiment Design

在同一大小开启 profiler，再单独跑正常事件计时。

### Related Technologies

traffic model、hardware counters

</details>

## Research Question 5 · 如果中间值被第二个消费者依赖，怎样决定是否保留？

<details>
<summary>参考思路与答案</summary>

### Hints

权衡重算成本和读写成本。

### Reference Answer

能一起融合可避免中间缓冲。单独消费者也可能选择重算或继续用缓冲，根据有无额外算术、依赖、布局决定。

### Further Discussion

融合也可能提高寄存器压力。

### Experiment Design

增加第二消费者，对照共享中间结果和双重重算。

### Related Technologies

producer-consumer fusion、recomputation

</details>
