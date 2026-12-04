# Day 21 · 研究问题

先写预测和可证伪的测量，再展开答案。

## Research Question 1 · 什么证据能支持指定 shape 下的加速？

<details>
<summary>参考思路与答案</summary>

### Hints

两个运行必须共享比较的关键条件。

### Reference Answer

同 Git、设备、构建、精度与 shape 下通过相同 oracle。比较多次运行，保存中位与原始 CSV。

### Further Discussion

结论范围包括候选集和测量条件。

### Experiment Design

选重合 shape 两个，每个独立重跑对照，保存证据索引。

### Related Technologies

reproducibility、benchmark

</details>

## Research Question 2 · 如何区分减少 DRAM 流量与提高计算利用率？

<details>
<summary>参考思路与答案</summary>

### Hints

挑选具有不同因果含义的指标。

### Reference Answer

分别记录 DRAM bytes、执行时间、SM 计算指标与工作量，检查实际字节是否减少，以及单位时间运算是否增加。

### Further Discussion

两种效果可以共同发生。

### Experiment Design

用 Roofline 的两层流量和设备指标从两方向检验。

### Related Technologies

DRAM、SM throughput、Roofline

</details>

## Research Question 3 · 发现 speedup 小于 1 应该怎么处理？

<details>
<summary>参考思路与答案</summary>

### Hints

先确认比较完整，再找线索。

### Reference Answer

保留结果，复跑并排除环境差异。检查该 shape 的尾部比例、launch 资源、时钟和内存层。

### Further Discussion

同一个优化在不同形状的适用性可能不同。

### Experiment Design

用三轴尾部和整倍数对照该配置。

### Related Technologies

regression analysis、tile efficiency

</details>

## Research Question 4 · LeetCUDA 的 tiled kernel 可直接替换本课程的实现吗？

<details>
<summary>参考思路与答案</summary>

### Hints

核对逻辑尺寸、tail 和同步约束。

### Reference Answer

先检查 dispatch 条件以及每条访问是否受保护，再用同一个 oracle 验证覆盖范围。使用案例的假定可能不同。

### Further Discussion

直接读源码就能找一批需增加测试的条件。

### Experiment Design

给两种实现设计非倍数 M、N、K 测试，不满足约束时保留受限调用。

### Related Technologies

kernel contract、LeetCUDA

</details>

## Research Question 5 · 如何选择下一项有信息增益的优化？

<details>
<summary>参考思路与答案</summary>

### Hints

观察最可能的瓶颈并保持一个自变量。

### Reference Answer

提出机制、预测可量化变化和反证。例如固定时序，对已观察到的重复流量测试更大复用。

### Further Discussion

先确定性能差距是否可重复，避免对随机噪声优化。

### Experiment Design

写成一条 Task、输入、方案及观测矩阵，并保留对照。

### Related Technologies

hypothesis testing、performance optimization

</details>
