# Day 56 · 研究题

先写下猜想，再展开参考思路。

## Research Question 1 · 如何定位一条慢请求？

<details>
<summary>提示与参考思路</summary>

### Hints

列出所有可单独观测的区间。

### Reference Answer

先测队列、首段、生成和完成，再对照缓存和负载，不用单一总时间猜因果。

### Further Discussion

服务端与客户端时间有不同边界。

### Experiment Design

为两个相同请求保存并发队列和流式结果。

### Related Technologies

Latency attribution

</details>

## Research Question 2 · Day 03 的访存与 KV 缓存有何联系？

<details>
<summary>提示与参考思路</summary>

### Hints

区分需要的逻辑数据和须移动的物理数据。

### Reference Answer

两者都需明确访问层次，缓存或布局可改变实际流量。

### Further Discussion

GPU sector 与服务缓存块的粒度不同。

### Experiment Design

分别写出本课的 sector 与 KV 预算。

### Related Technologies

Memory hierarchy

</details>

## Research Question 3 · 怎样保留公平的两引擎比较？

<details>
<summary>提示与参考思路</summary>

### Hints

锁定模型、提示与硬件。

### Reference Answer

使用同一协议、模板、采样限制、并发与计时口径，检查实际 token 和失败率。

### Further Discussion

不同缓存策略需写明条件。

### Experiment Design

完成冷/暖各一组并归档原始样本。

### Related Technologies

Serving benchmark

</details>

## Research Question 4 · 课程产出与学会分别看什么？

<details>
<summary>提示与参考思路</summary>

### Hints

读现有状态表。

### Reference Answer

课程取决于文件与验证，个人学习需要独立解题与实验解释。

### Further Discussion

可从一页复盘找到待补证据。

### Experiment Design

选单个尚未验证技能，设计新例题。

### Related Technologies

Assessment

</details>

## Research Question 5 · 下一项研究怎样避免越做越散？

<details>
<summary>提示与参考思路</summary>

### Hints

把问题限制成可验证的一个变化。

### Reference Answer

写一个假设，固定其余因素，确定能反驳它的最小试验。

### Further Discussion

有了小实验再扩大形状或硬件范围。

### Experiment Design

从 NVIDIA GPU 算子优化或模型服务中选一项写实验计划。

### Related Technologies

Experimental design

</details>
