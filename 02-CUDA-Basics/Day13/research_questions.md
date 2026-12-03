# Day 13 · 研究问题

先写预测和可证伪的测量，再展开答案。

## Research Question 1 · API 返回比整段传输完成快，足以说明设备发生了重叠吗？

<details>
<summary>参考思路与答案</summary>

### Hints

标记主机和设备时钟上的不同事件。

### Reference Answer

不足以推导设备重叠。还需要在设备时间线上确认至少两个有意义区间同时发生。

### Further Discussion

异步 API 可把主机等待后移，即使设备上仍顺序执行。

### Experiment Design

对两种内存类型同时记录端到端墙钟和 CUDA 设备活动。

### Related Technologies

Nsight Systems、GPU copy engine

</details>

## Research Question 2 · 如何在线程或 stream 之间安全复用设备缓冲区？

<details>
<summary>参考思路与答案</summary>

### Hints

观察读旧数据的最后一项任务。

### Reference Answer

本课同槽任务顺序固定。跨流共享时，记录该槽旧任务结束事件，新的 owner 等待其完成。

### Further Discussion

把一个依赖写成全设备同步会限制无关工作。

### Experiment Design

画出三个块两个槽的顺序，再为轮流切换 owner 添加事件。

### Related Technologies

CUDA event、cudaStreamWaitEvent

</details>

## Research Question 3 · 如何在四种基础配置之外分离两个 stream 的作用？

<details>
<summary>参考思路与答案</summary>

### Hints

固定内存种类和每次提交的 API。

### Reference Answer

加一组单流 async pinned 并保持所有输入一致。两个异步 pinned 条件只改变流数量及各自必需的设备槽。

### Further Discussion

还可以固定总设备缓冲大小，标记实际占用以避免同时改变资源预算。

### Experiment Design

先比较一流/两流，再用 profiler 确认 H2D、D2H 和 kernel 分布。

### Related Technologies

单因素对照、资源匹配

</details>

## Research Question 4 · chunk_size 逐渐减小时，为何结果可能先变好再变差？

<details>
<summary>参考思路与答案</summary>

### Hints

考虑每块固定的提交成本和部分流水线的启动、收尾。

### Reference Answer

更细分块提供更多重叠机会，过细时重复拷贝调用和 kernel launch 会吃掉收益。

### Further Discussion

设备的最优分块还会随输入和 kernel 计算量改变。

### Experiment Design

锁定总 N，成倍扫描 chunk_size，记录每组分块数和中位数。

### Related Technologies

chunk tuning、launch overhead

</details>

## Research Question 5 · 怎样判断两个拷贝方向的并发能力？

<details>
<summary>参考思路与答案</summary>

### Hints

区分设备属性中可能性与具体请求实际发生的情况。

### Reference Answer

报告 asyncEngineCount，然后在时间线上观察 H2D、D2H 的重叠。报告 stream 及提交顺序，并把 kernel 区间单独辨识。

### Further Discussion

驱动、互连和任务占用也影响观察结果。

### Experiment Design

同一设备使用固定 N 和三种 chunk_size，逐一保存设备活动与环境。

### Related Technologies

PCIe、DMA、copy engine

</details>
