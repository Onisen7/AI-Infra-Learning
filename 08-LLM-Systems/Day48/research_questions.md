# Day 48 · 研究题

先写下猜想，再展开参考思路。

## Research Question 1 · 为何这个短训练会很快降低损失？

<details>
<summary>提示与参考思路</summary>

### Hints

数据模式有多单一？

### Reference Answer

只有四个字符和重复规律，模型只需记住很少的转换。

### Further Discussion

自然语言难度不同。

### Experiment Design

保持模型，替换成更复杂短串后记录损失。

### Related Technologies

Overfitting

</details>

## Research Question 2 · 一步生成如何改变下一步？

<details>
<summary>提示与参考思路</summary>

### Hints

下一步输入含刚选中的 ID。

### Reference Answer

预测被追加到前缀，成为下一次条件。

### Further Discussion

一次错误可传播到后续位置。

### Experiment Design

让首步改选第二名并记录结果。

### Related Technologies

Autoregressive decode

</details>

## Research Question 3 · 为什么要给启动种子？

<details>
<summary>提示与参考思路</summary>

### Hints

权重随机初始化。

### Reference Answer

固定种子让控制实验容易复现。

### Further Discussion

不同设备和版本仍可带来数值差别。

### Experiment Design

同设备比较两个初始种子。

### Related Technologies

Reproducibility

</details>

## Research Question 4 · 训练 loss 与验证 loss 怎样区分？

<details>
<summary>提示与参考思路</summary>

### Hints

看每个评估集是否参与更新。

### Reference Answer

训练 loss 衡量已见样本，验证 loss 看独立数据。

### Further Discussion

缓存重叠窗口可造成隐式泄露。

### Experiment Design

按文本分区后比较两个指标。

### Related Technologies

Evaluation

</details>

## Research Question 5 · 窗口截断损失了什么？

<details>
<summary>提示与参考思路</summary>

### Hints

超过 context 的 token 被排除。

### Reference Answer

模型只能使用最近的有限上下文，位置随此实现的局部窗口重新计算。

### Further Discussion

其它模型有不同位置与滑窗策略。

### Experiment Design

对比短提示和超长重复提示。

### Related Technologies

Context window

</details>
