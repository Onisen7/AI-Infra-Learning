# Day 19 · 研究问题

先写预测和可证伪的测量，再展开答案。

## Research Question 1 · 同一个 kernel 可以有多个 AI 吗？

<details>
<summary>参考思路与答案</summary>

### Hints

说出字节是在哪里计量的。

### Reference Answer

用 DRAM 和 L2 流量分别得到对应层的 AI。同一执行的算术工作量和两层流量定义要一致。

### Further Discussion

可再加入 shared memory 等层级上限。

### Experiment Design

采集两个层级的读写流量，分别填入计算器。

### Related Technologies

hierarchical Roofline

</details>

## Research Question 2 · 什么情况下主存 Roofline 会改变斜率？

<details>
<summary>参考思路与答案</summary>

### Hints

斜边的斜率对应指定内存层的带宽。

### Reference Answer

更换实际设备、频率、层级或由读写模式决定的可持续带宽时，斜率会相应改变。

### Further Discussion

乐观规格和可持续带宽可作为两个独立假设。

### Experiment Design

为相同形状使用实际带宽与理论峰值算上限，记录证据。

### Related Technologies

memory bandwidth、sustainable throughput

</details>

## Research Question 3 · 为什么理想流量可能小于或大于 profiler 观测？

<details>
<summary>参考思路与答案</summary>

### Hints

考虑跨 kernel cache 重用与存储写回。

### Reference Answer

冷输入可能被重复读取，热输入也可能留在 cache 而很少访问 DRAM。理想单程模型只给一个清晰的输入输出基线。

### Further Discussion

报告冷/热运行条件和分配范围。

### Experiment Design

先跑单次，再跑连续多次 event 计时并对照统计范围。

### Related Technologies

cache reuse、profiling replay

</details>

## Research Question 4 · 为什么 compute ceiling 左侧也可能表现得很低？

<details>
<summary>参考思路与答案</summary>

### Hints

了解上限并不规定实际运行值。

### Reference Answer

较低的算术强度给出带宽上限，launch、分支和低 occupancy 仍可让实际性能再次下降。

### Further Discussion

一部分快速小规模测量可能受事件分辨率影响。

### Experiment Design

用不同 shape 比较同一 kernel 的理论点与实测点。

### Related Technologies

launch overhead、timing resolution

</details>

## Research Question 5 · 怎样避免把算法 FLOP 数与硬件指令次数混用？

<details>
<summary>参考思路与答案</summary>

### Hints

想一想填零、FMA 和矢量操作。

### Reference Answer

用明确标注的 2MNK 作算法工作量，另用工具定义统计硬件运算。边界空工作和 FMA 计数会让两者不同。

### Further Discussion

当两列趋势不一致时检查 inactive lane 和循环。

### Experiment Design

比较整 tile 尺寸和同量级带尾部尺寸，记录两种口径。

### Related Technologies

FMA、hardware counters

</details>
