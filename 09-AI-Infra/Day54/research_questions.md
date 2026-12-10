# Day 54 · 研究题

先写下猜想，再展开参考思路。

## Research Question 1 · 为何先跳过 role？

<details>
<summary>提示与参考思路</summary>

### Hints

何时用户能看见正文？

### Reference Answer

角色消息只描述来源，第一段正文才触发本课时点。

### Further Discussion

工具调用或推理字段可有不同口径。

### Experiment Design

将 role 与 content 的发送间隔拉长。

### Related Technologies

TTFT

</details>

## Research Question 2 · 为何结束事件有用？

<details>
<summary>提示与参考思路</summary>

### Hints

网络可能中途断开。

### Reference Answer

DONE 表示该流完整返回，截断的流只适合作为失败证据。

### Further Discussion

服务可以返回显式出错事件。

### Experiment Design

删除最后一个事件并运行解析。

### Related Technologies

Streaming error

</details>

## Research Question 3 · 首段正文是否精确对应一枚 token？

<details>
<summary>提示与参考思路</summary>

### Hints

考虑框架缓冲与 chunk。

### Reference Answer

片段可能聚合多个 tokenizer token，网络发送时机也有偏差。

### Further Discussion

服务内部时间可另作证据。

### Experiment Design

比较事件数与 usage。

### Related Technologies

SSE、Tokenizer

</details>

## Research Question 4 · 为何用单调时钟？

<details>
<summary>提示与参考思路</summary>

### Hints

系统墙钟可被校准。

### Reference Answer

使用只前进的计时器计算间隔，避免钟面跳变。

### Further Discussion

分布式测量还需定义不同节点的时间来源。

### Experiment Design

同一请求从同一客户端取三个时点。

### Related Technologies

perf_counter

</details>

## Research Question 5 · 如何对照两个服务的测量？

<details>
<summary>提示与参考思路</summary>

### Hints

首先固定环境与参数。

### Reference Answer

相同模型、长度、并发和计时方法才能比较。

### Further Discussion

记录失败和输出 token 分布，避免只看成功均值。

### Experiment Design

保存同一批请求及原始 usage。

### Related Technologies

Reproducibility

</details>
