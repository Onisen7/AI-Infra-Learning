# Day 52 · 研究题

先写下猜想，再展开参考思路。

## Research Question 1 · 为什么连续批处理能缩短 C 的排队？

<details>
<summary>提示与参考思路</summary>

### Hints

找 B 刚释放的槽。

### Reference Answer

C 可在下一迭代加入，整批则等 A。

### Further Discussion

效果受请求到达和长度分布影响。

### Experiment Design

将 C 的到达时间后移并对比。

### Related Technologies

Scheduling

</details>

## Research Question 2 · 有空槽一定能接新请求吗？

<details>
<summary>提示与参考思路</summary>

### Hints

还有 KV 和 prefill。

### Reference Answer

真实引擎可能同时受显存块、步预算和计算限制。

### Further Discussion

模拟只保留单一约束。

### Experiment Design

给长 prefill 请求增加预填阶段。

### Related Technologies

Admission control

</details>

## Research Question 3 · 为什么做同一负载对照？

<details>
<summary>提示与参考思路</summary>

### Hints

策略之外还可能改变输入规模。

### Reference Answer

相同到达、生成长度和容量有助于归因。

### Further Discussion

设备实测需附模型及环境。

### Experiment Design

为两个策略固定同一次输入。

### Related Technologies

Fair benchmark

</details>

## Research Question 4 · 吞吐与尾部延迟一定同向吗？

<details>
<summary>提示与参考思路</summary>

### Hints

比较平均资源利用和慢请求。

### Reference Answer

调度可提升总处理量，同时改变部分请求的等待。两类指标各自测。

### Further Discussion

记录请求粒度样本。

### Experiment Design

加入一个超长请求并画完成时点。

### Related Technologies

Tail latency

</details>

## Research Question 5 · 如何验证不会漏请求？

<details>
<summary>提示与参考思路</summary>

### Hints

每个 job 要一个开始和完成。

### Reference Answer

检查请求 ID 唯一，保持 FIFO 且不重复 admission。

### Further Discussion

异常退出还需释放槽。

### Experiment Design

改变随机到达但保存预期 ID 集合。

### Related Technologies

Correctness

</details>
