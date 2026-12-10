# Day 45 · 研究题

先写下猜想，再展开参考思路。

## Research Question 1 · 为什么先 reshape 再 transpose？

<details>
<summary>提示与参考思路</summary>

### Hints

先把通道拆成相邻 H 和 D。

### Reference Answer

reshape 细分 C，transpose 将 H 移至输入 API 期待的位置。

### Further Discussion

交换顺序前要确认轴语义。

### Experiment Design

在 2×3×4 上追踪一个值。

### Related Technologies

Layout

</details>

## Research Question 2 · 如何检查 head 混用了不同 batch？

<details>
<summary>提示与参考思路</summary>

### Hints

选择批间可区分的值。

### Reference Answer

换掉另一批输入，当前批结果应相同。

### Further Discussion

测试时把 dropout 关闭。

### Experiment Design

构造两批分别加不同量的 V。

### Related Technologies

Batch independence

</details>

## Research Question 3 · D 增减会影响哪一项？

<details>
<summary>提示与参考思路</summary>

### Hints

回看 Day 44 的缩放。

### Reference Answer

分数点积长度和 sqrt(D) 都改变。

### Further Discussion

优化时资源使用也随之变化。

### Experiment Design

固定 C，改变 H 后记录形状。

### Related Technologies

Head dimension

</details>

## Research Question 4 · 为什么需要恢复原来的时间轴？

<details>
<summary>提示与参考思路</summary>

### Hints

合并只该拼接同一 token 的 head。

### Reference Answer

先恢复 B、T、H、D 的顺序才能不混合时间。

### Further Discussion

有的实现还需要连续存储。

### Experiment Design

用各坐标可区分的序列改错比较。

### Related Technologies

Transpose

</details>

## Research Question 5 · 怎样检查未来 token 对所有 head 都不可见？

<details>
<summary>提示与参考思路</summary>

### Hints

分别改未来 V 的多个通道。

### Reference Answer

因果成立时，早期 token 的所有通道输出保持。

### Further Discussion

独立参考按 head 对拍。

### Experiment Design

改变最后一位置的 V 再检查前两个位置。

### Related Technologies

Causal attention

</details>
