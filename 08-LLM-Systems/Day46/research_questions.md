# Day 46 · 研究题

先写下猜想，再展开参考思路。

## Research Question 1 · 为何目标恰好偏移一位？

<details>
<summary>提示与参考思路</summary>

### Hints

每个位置的任务是什么？

### Reference Answer

在当前位置及其前文条件下预测下一项。

### Further Discussion

改目标偏移会改变训练任务。

### Experiment Design

手算一串字符的三对输入目标。

### Related Technologies

Next-token prediction

</details>

## Research Question 2 · 最大合法起点如何推导？

<details>
<summary>提示与参考思路</summary>

### Hints

最后一个目标的源索引。

### Reference Answer

start+T 必须小于 N，所以 start≤N−T−1。

### Further Discussion

同样适用于随机采样范围。

### Experiment Design

扫起点并核对最后一个成功例。

### Related Technologies

Bounds

</details>

## Research Question 3 · 词表顺序为何要持久化？

<details>
<summary>提示与参考思路</summary>

### Hints

编码和解码必须对齐。

### Reference Answer

相同编号要始终指向同一个字符。

### Further Discussion

模型权重也按这个顺序储存。

### Experiment Design

改变词表顺序并观察输出解释。

### Related Technologies

Tokenizer

</details>

## Research Question 4 · 为什么要先分区再采样？

<details>
<summary>提示与参考思路</summary>

### Hints

相邻窗口常有大量重叠。

### Reference Answer

分区后切窗可防止同一段上下文同时进入训练和验证。

### Further Discussion

还要依据实际语料选择拆分方式。

### Experiment Design

比较文件级拆分与打乱重叠窗口。

### Related Technologies

Dataset splitting

</details>

## Research Question 5 · 如何查看训练前的标签错误？

<details>
<summary>提示与参考思路</summary>

### Hints

挑一段可以手算的短文本。

### Reference Answer

打印 ID 以及解码出的 x、y，并检查每个对应位置。

### Further Discussion

正常 loss 不一定马上暴露语义错位。

### Experiment Design

故意加一位偏移并检查边界。

### Related Technologies

Data validation

</details>
