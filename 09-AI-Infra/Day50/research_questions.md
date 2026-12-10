# Day 50 · 研究题

先写下猜想，再展开参考思路。

## Research Question 1 · 为什么块可以物理不连续？

<details>
<summary>提示与参考思路</summary>

### Hints

中间有哪层映射？

### Reference Answer

块表把逻辑块位置解释成物理地址。

### Further Discussion

设备注意力实现需要读取该映射。

### Experiment Design

画间隔的两块并查三个位置。

### Related Technologies

PagedAttention

</details>

## Research Question 2 · 块越小是否一定更好？

<details>
<summary>提示与参考思路</summary>

### Hints

权衡空槽与元数据。

### Reference Answer

小块尾部浪费可能少，表项和访问管理可能更多。

### Further Discussion

真实表现依赖负载。

### Experiment Design

用同一请求集合比较块大小 4 与 8。

### Related Technologies

Block size

</details>

## Research Question 3 · 容量不足的失败要保护什么？

<details>
<summary>提示与参考思路</summary>

### Hints

查看原块表和空闲块。

### Reference Answer

应保证此次请求要么完整扩容，要么保留原有状态。

### Further Discussion

生产系统还要管理并发。

### Experiment Design

构造一个只差一块的反例。

### Related Technologies

Resource accounting

</details>

## Research Question 4 · 共享前缀可能节省哪里？

<details>
<summary>提示与参考思路</summary>

### Hints

找出重复的历史 K/V。

### Reference Answer

同一模型和相同上下文中的前缀可引用同一批缓存块。

### Further Discussion

独写与淘汰时需正确管理所有引用。

### Experiment Design

用两条相同开头的请求估算容量。

### Related Technologies

Prefix sharing

</details>

## Research Question 5 · 模型预算为何不等于 GPU 实测？

<details>
<summary>提示与参考思路</summary>

### Hints

还有权重、临时量、元数据。

### Reference Answer

模型只看缓存有效量或块内空槽，GPU 总用量有更多组成。

### Further Discussion

报告需要明确层级。

### Experiment Design

分别记录估算和服务工具实际结果。

### Related Technologies

Memory profiling

</details>
