# Day 53 · 研究题

先写下猜想，再展开参考思路。

## Research Question 1 · 为何相同后缀不够？

<details>
<summary>提示与参考思路</summary>

### Hints

后缀计算依赖前文。

### Reference Answer

位于不同前缀后的 K/V 不一定一致。要求从第一个位置开始匹配。

### Further Discussion

模型和配置也是匹配约束。

### Experiment Design

用相同后缀不同前缀的例子验证。

### Related Technologies

Causal context

</details>

## Research Question 2 · trie 与 radix 结构有何联系？

<details>
<summary>提示与参考思路</summary>

### Hints

考虑合并只有一个孩子的路径。

### Reference Answer

radix 压缩路径，仍保留匹配和分叉。

### Further Discussion

实际系统还记录缓存与引用。

### Experiment Design

把例图手工压缩。

### Related Technologies

Trie、Radix tree

</details>

## Research Question 3 · 怎样验证冷前缀是真冷？

<details>
<summary>提示与参考思路</summary>

### Hints

明确缓存初始状态。

### Reference Answer

重启或使用确实不同的前缀；记录是否已有热身请求。

### Further Discussion

初始化热身和缓存命中是不同因素。

### Experiment Design

保留双引擎原始状态信息。

### Related Technologies

Benchmark

</details>

## Research Question 4 · 缓存命中如何影响 TTFT？

<details>
<summary>提示与参考思路</summary>

### Hints

关注需要新计算的 prompt 部分。

### Reference Answer

重用已有结果可能减少预填，仍受调度和输出策略影响。

### Further Discussion

以服务指标和客户端时钟共同验证。

### Experiment Design

保持生成长度与并发一致对比。

### Related Technologies

Prefill、TTFT

</details>

## Research Question 5 · 有限容量怎样改变效果？

<details>
<summary>提示与参考思路</summary>

### Hints

考虑高频和低频前缀竞争。

### Reference Answer

淘汰会让先前出现的序列再次成为 miss。

### Further Discussion

策略需随负载验证。

### Experiment Design

设置一个小容量模拟频繁重复与长尾。

### Related Technologies

Eviction

</details>
