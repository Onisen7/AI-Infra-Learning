# Day 49 · 研究题

先写下猜想，再展开参考思路。

## Research Question 1 · 为何以前的 K/V 可以重用？

<details>
<summary>提示与参考思路</summary>

### Hints

因果模型的历史位置看不到未来。

### Reference Answer

新 token 不会改变旧位置的输入和注意力输出，可以复用历史向量。

### Further Discussion

需要同一模型、位置规定与上下文。

### Experiment Design

逐步对拍缓存。

### Related Technologies

KV cache

</details>

## Research Question 2 · 为何单步不直接加普通三角 mask？

<details>
<summary>提示与参考思路</summary>

### Hints

这一行查询对应历史中的最后位置。

### Reference Answer

单步缓存给它的键都允许访问。矩形 mask 若按首行对齐会屏蔽应可看的键。

### Further Discussion

多个新增查询时需要对应实际偏移。

### Experiment Design

给 1×4 分数行画出可见范围。

### Related Technologies

Rectangular attention

</details>

## Research Question 3 · 缓存字节何时比预算高？

<details>
<summary>提示与参考思路</summary>

### Hints

区分有效负载和分配。

### Reference Answer

块内空位、临时复制、元数据或预留都可能增加占用。

### Further Discussion

模型权重另占空间。

### Experiment Design

从有效字节加入按块向上取整的估算。

### Related Technologies

Memory accounting

</details>

## Research Question 4 · 怎样用有限上下文处理更长序列？

<details>
<summary>提示与参考思路</summary>

### Hints

考虑位置与截断。

### Reference Answer

可采用重算滑窗或定义专门的缓存淘汰策略，并保持模型位置语义。

### Further Discussion

不能只丢元素而忽略位置。

### Experiment Design

用超过最大长度的输入记录错误和规划。

### Related Technologies

Context policy

</details>

## Research Question 5 · 什么指标最能观察单步节约？

<details>
<summary>提示与参考思路</summary>

### Hints

分清预填、单步和整请求。

### Reference Answer

记录首 token 延迟、平均单步时间和端到端时间。

### Further Discussion

复制等开销可能部分抵消重算节约。

### Experiment Design

同模型同长度，对照缓存和重算。

### Related Technologies

TTFT、Decode

</details>
