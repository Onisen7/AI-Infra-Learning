# Day 16 · 研究问题

先写预测和可证伪的测量，再展开答案。

## Research Question 1 · 为什么第一次 barrier 后才能读 A、B tile？

<details>
<summary>参考思路与答案</summary>

### Hints

每个输出使用其他线程加载的值。

### Reference Answer

等所有参与者完成写入后才能安全读取本轮 tile。

### Further Discussion

只有 warp 内协作时同步范围才可能缩小。

### Experiment Design

选择 T=16，画一个输出从四个不同 warp 的 A/B 装载读取什么。

### Related Technologies

barrier、共享内存可见性

</details>

## Research Question 2 · 怎样同时处理 M、N、K 三个尾部？

<details>
<summary>参考思路与答案</summary>

### Hints

区分阶段读取和输出写入。

### Reference Answer

对 A 的 M/K 和 B 的 K/N 分别判断，超出时填零。所有线程参加同步，仅 M/N 有效项写回。

### Further Discussion

测试 17×23×19 还能覆盖多于一轮 K tile。

### Experiment Design

CPU 对拍上述尺寸，再跑 1×1×1 和 16×16×16。

### Related Technologies

tail predication、padding

</details>

## Research Question 3 · 从 T=8 到 T=16，完整 tile 的逻辑读取变化如何？

<details>
<summary>参考思路与答案</summary>

### Hints

先按每个乘加和合作加载分别计数。

### Reference Answer

单个完整 tile 步的合作读取从 128 增到 512，单次 tile 在三轴的工作则扩大八倍。两者的朴素对照理论复用分别是 8 和 16。

### Further Discussion

同总 shape 下 grid 与 K 迭代数也会变化。

### Experiment Design

算完整维度和尾部两种请求量，再与设备计数器对照。

### Related Technologies

cooperative load、cache sectors

</details>

## Research Question 4 · 为什么资源增大有时反而让优化更慢？

<details>
<summary>参考思路与答案</summary>

### Hints

考虑每块线程数和共享数组。

### Reference Answer

资源增大可能减少驻留 block，减弱延迟隐藏，还可能在小矩阵产生更多边界空槽。

### Further Discussion

设备与编译器决定实际驻留和寄存器数。

### Experiment Design

比较两个 tile 的 shared footprint、block size 及输出中位时间。

### Related Technologies

occupancy、SM 资源

</details>

## Research Question 5 · 如何验证 tile 复用实际减少了显存流量？

<details>
<summary>参考思路与答案</summary>

### Hints

知道源代码请求与 DRAM 观测的层次不同。

### Reference Answer

固定设备和形状，对比 profiler 的 L1/L2 sector 指标与 DRAM Bytes。解释 cache 和读合并可能导致的差异。

### Further Discussion

不能拿不同计数定义直接相除。

### Experiment Design

正式测时和 profiler 分开跑，保存原始 CSV、工具版本与指标定义。

### Related Technologies

Nsight Compute、DRAM traffic

</details>
