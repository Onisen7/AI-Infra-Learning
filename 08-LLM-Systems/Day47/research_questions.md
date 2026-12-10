# Day 47 · 研究题

先写下猜想，再展开参考思路。

## Research Question 1 · 为何 loss 用 logits 而不是先做 softmax？

<details>
<summary>提示与参考思路</summary>

### Hints

核对 PyTorch 的接口合同。

### Reference Answer

接口对输入应用数值稳定组合。预先 softmax 会改变输入含义。

### Further Discussion

数学手算仍可以用概率。

### Experiment Design

比较固定 logits 的手算与 API。

### Related Technologies

Cross entropy

</details>

## Research Question 2 · 位置嵌入解决什么？

<details>
<summary>提示与参考思路</summary>

### Hints

只有 token ID 看不出出现位置。

### Reference Answer

给相同 token 在不同位置不同输入表征。

### Further Discussion

另一类方案还能在注意力里编码相对位置。

### Experiment Design

固定 ID 并比较不同位置的嵌入。

### Related Technologies

Positional encoding

</details>

## Research Question 3 · 怎样检查因果泄露？

<details>
<summary>提示与参考思路</summary>

### Hints

改动未来输入。

### Reference Answer

前缀 logits 应保持同值，保持推理环境稳定可对照。

### Further Discussion

若有 train-mode dropout 应先关掉随机性。

### Experiment Design

改变末位置并比较前缀。

### Related Technologies

Causal invariance

</details>

## Research Question 4 · 梯度有限为什么仍不代表收敛？

<details>
<summary>提示与参考思路</summary>

### Hints

区分计算图有效和优化结果。

### Reference Answer

有限梯度表明可更新参数，是否收敛需要训练和验证。

### Further Discussion

还需监测模型及数据范围。

### Experiment Design

反向一次、再重复数步并记录 loss。

### Related Technologies

Autograd

</details>

## Research Question 5 · 如何验证目标没有展平错位？

<details>
<summary>提示与参考思路</summary>

### Hints

按两个位置手工对应索引。

### Reference Answer

在 logits 和标签上用同一 B、T 展开顺序。

### Further Discussion

用对每个位置不同的期望分数更容易发现错位。

### Experiment Design

设计只在一条位置预测正确的测试。

### Related Technologies

Shape alignment

</details>
