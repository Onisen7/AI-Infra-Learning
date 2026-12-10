# Day 51 · 研究题

先写下猜想，再展开参考思路。

## Research Question 1 · 为何保存实际 usage？

<details>
<summary>提示与参考思路</summary>

### Hints

输出常提前停止。

### Reference Answer

上限和实际长度可能不同，吞吐应使用实际生成 token。

### Further Discussion

文本字数也不能当作 token 长度。

### Experiment Design

比较不同 max_tokens 的 usage。

### Related Technologies

Tokenization

</details>

## Research Question 2 · 怎样让两个引擎使用同一输入？

<details>
<summary>提示与参考思路</summary>

### Hints

请求 JSON 可一样，但聊天模板也要看。

### Reference Answer

固定模型、消息、模板和采样参数，再核对实际 prompt_tokens。

### Further Discussion

记录版本及运行配置。

### Experiment Design

发送相同消息并对照 usage。

### Related Technologies

Chat template

</details>

## Research Question 3 · 404 能表明模型质量吗？

<details>
<summary>提示与参考思路</summary>

### Hints

定位请求是否进入模型服务。

### Reference Answer

先核查路由、服务和模型名。内容质量要成功返回后才能评估。

### Further Discussion

区分 HTTP 状态与结构。

### Experiment Design

查 models 列表并试一个合法 ID。

### Related Technologies

HTTP diagnostics

</details>

## Research Question 4 · 非流式延迟测到什么？

<details>
<summary>提示与参考思路</summary>

### Hints

回包在生成完成后到达。

### Reference Answer

整条请求结束时间含网络、调度和计算。首 token 时间需要流式观测。

### Further Discussion

客户端和服务端指标含义不同。

### Experiment Design

对同一请求选择流式和非流式。

### Related Technologies

TTFT

</details>

## Research Question 5 · 缺少真实服务时怎样保留学习证据？

<details>
<summary>提示与参考思路</summary>

### Hints

能验证的是什么层？

### Reference Answer

在 CPU 验证请求契约和解析，把服务与性能字段标为待实际运行。

### Further Discussion

保留真实复现命令。

### Experiment Design

用两类坏回包测试错误处理。

### Related Technologies

Protocol validation

</details>
