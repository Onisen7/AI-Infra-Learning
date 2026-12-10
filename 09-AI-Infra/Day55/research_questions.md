# Day 55 · 研究题

先写下猜想，再展开参考思路。

## Research Question 1 · 为何 p95 比平时看上去慢？

<details>
<summary>提示与参考思路</summary>

### Hints

观察排序后靠近尾端的值。

### Reference Answer

p95 描述距离慢端较近的样本位置，不同于典型中间值。

### Further Discussion

样本很小时它容易等于最大值。

### Experiment Design

用样本 5 和 20 重算。

### Related Technologies

Tail latency

</details>

## Research Question 2 · 为什么吞吐要用批次时钟？

<details>
<summary>提示与参考思路</summary>

### Hints

并发请求会重叠。

### Reference Answer

分母用观察期间的真实墙钟，避免将重叠的时段重复计入。

### Further Discussion

需要注明预热是否入窗口。

### Experiment Design

画两条重叠请求的时间线。

### Related Technologies

Throughput

</details>

## Research Question 3 · 失败样本怎么影响结论？

<details>
<summary>提示与参考思路</summary>

### Hints

延迟只在成功样本上测到。

### Reference Answer

报告失败率，不能用稀少成功样本掩盖高失败率。

### Further Discussion

吞吐分子仍是成功输出。

### Experiment Design

对照两批同成功延迟但失败率不同的记录。

### Related Technologies

Reliability

</details>

## Research Question 4 · 如何比较冷暖缓存？

<details>
<summary>提示与参考思路</summary>

### Hints

分别控制前缀重合。

### Reference Answer

统一预热和缓存初态，保留相同生成限制并检查实际输入。

### Further Discussion

不同模板可改变 token 数。

### Experiment Design

用两个提示组做分层统计。

### Related Technologies

Prefix cache

</details>

## Research Question 5 · 何时选择测更多并发档？

<details>
<summary>提示与参考思路</summary>

### Hints

先了解单请求与已有少量结果。

### Reference Answer

可以逐步扫描线程数，比较吞吐和延迟拐点。

### Further Discussion

保持本机授权服务范围和合法请求。

### Experiment Design

记录 1、2、4 的真实样本。

### Related Technologies

Load testing

</details>
