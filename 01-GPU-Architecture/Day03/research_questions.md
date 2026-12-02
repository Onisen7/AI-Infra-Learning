# Day 3 · 开放性研究问题

先写自己的假设，再展开参考思路和实验方案。

## Research Question 1 · 扇区数增加会直接让 GPU 耗时同比例增加吗？

<details>
<summary>参考思路与答案</summary>

### Hints

画出一个扇区被相邻 warp 重复访问的情况。

### Reference Answer

请求层扇区数描述每个 warp 如何覆盖地址。同一扇区可能被不同 warp 重用，进而命中 L1/L2。时间也受地址计算、吞吐和并发影响。

### Further Discussion

区分 L1 请求、L2 命中和 DRAM 流量，再看关键瓶颈。

### Experiment Design

固定 N 和 Block Size，对 stride 1、2、8 重复计时，另做 profiler 采样。比较 L1/TEX 的读取扇区、DRAM 读字节和中位时间。

### Related Technologies

Cache hierarchy、Nsight Compute、Roofline。

</details>

## Research Question 2 · 偏移一个 FP32 元素为什么未必使连续读取慢 25%？

<details>
<summary>参考思路与答案</summary>

### Hints

先比较一个 warp，再看相邻 warp。

### Reference Answer

孤立 warp 从 4 个扇区变为 5 个。连续 warp 的头尾常共享一个扇区，后续请求有机会命中缓存。整体耗时仍由实际访存层级和并行度决定。

### Further Discussion

用独立偏移实验控制读偏移与写回地址，区分 32 B sector 和更高层 cache line。

### Experiment Design

额外分配至少一个元素，固定输出不偏移，输入分别偏移 0 和 1。确保数据和边界正确，再比较扇区请求、缓存与时间。

### Related Technologies

Alignment、Offset Copy、Cache Reuse。

</details>

## Research Question 3 · 为什么 stride=8 与 stride=32 的理论扇区数一样，性能却可能不同？

<details>
<summary>参考思路与答案</summary>

### Hints

想象两种模式触及的扇区在地址空间上的间隔。

### Reference Answer

32 个 lane 各自落入不同扇区。stride=32 的地址跨度更大。同样的扇区数量允许不同的缓存局部性、跨 warp 复用与内存分区映射。

### Further Discussion

对比固定输出布局时的工作集大小和重复访问次序。

### Experiment Design

比较相同 N 的两种 stride，再扫描 N。记录运行时间、L1/TEX 扇区、L2 命中率和 DRAM 流量。

### Related Technologies

Memory partitions、L2 locality、Memory Workload Analysis。

</details>

## Research Question 4 · 如何让普通矩阵转置在读取和写回时都连续？

<details>
<summary>参考思路与答案</summary>

### Hints

把数据先放到可重新索引的片上 tile。

### Reference Answer

按行连续读入 shared memory，等同一个线程块的写入完成，再由不同线程按转置索引取出并沿输出行连续写回。片上访问本身仍受 bank conflict 约束。

### Further Discussion

将全局内存与共享内存限制分开分析，比较有无 padding。

### Experiment Design

找一个非方阵和一个不整除 tile 的尺寸，先写朴素版本与 CPU 对照。再加共享内存版，分别检查正确性、全局读写和 bank 指标。

### Related Technologies

Tiled Transpose、Barrier、Shared Memory Banks。

</details>

## Research Question 5 · 把相同的地址重新分配给原 warp 的不同 lane，会改善合并访问吗？

<details>
<summary>参考思路与答案</summary>

### Hints

只对比一条指令中活跃 lane 的地址集合。

### Reference Answer

如果地址集合保持不变，理论 32 B 扇区数也不变。如果重排让不同地址落入另一个 warp，就可能改变每条请求的扇区数。指令调度或后续操作也可能变化。

### Further Discussion

区分 lane shuffle 与跨 warp 布局变换对下游算子的影响。

### Experiment Design

用 CPU 模型比较连续、反序与跨 warp 分桶。再做两种扇区数相同的 permutation，检查 profiler 计数是否一致。

### Related Technologies

Lane permutation、Warp Shuffle、Tensor Layout。

</details>

## Research Question 6 · 报告中的有效逻辑带宽超过设备标称 DRAM 带宽时，怎样判断结果？

<details>
<summary>参考思路与答案</summary>

### Hints

先确认带宽公式的字节数和计时范围。

### Reference Answer

本课按算法的 8N B 除以每次 kernel 时间，读写可能经缓存满足。标称 DRAM 带宽对应设备外部显存接口，两种口径可不同。也要确认 N、采样批次分母和单位正确。

### Further Discussion

用不同工作集和 profiler 检查实际 DRAM 读写。

### Experiment Design

在小于和大于设备 L2 的配置各做一组。固定 stride，记录事件计时、实际 DRAM 字节和 L2 活动。

### Related Technologies

Effective bandwidth、DRAM throughput、Cache residency。

</details>
