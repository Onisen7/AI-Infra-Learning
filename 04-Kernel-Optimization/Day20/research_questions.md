# Day 20 · 研究问题

先写预测和可证伪的测量，再展开答案。

## Research Question 1 · 为什么按 shape 选配置？

<details>
<summary>参考思路与答案</summary>

### Hints

比较 tile 填充率和流水线容量。

### Reference Answer

M/N/K 决定输出网格、K 轮数和有效线程。合适的 tile 随工作负载变化。

### Further Discussion

输入布局和设备也应纳入结果 key。

### Experiment Design

比较方阵、窄高矩阵和短宽矩阵的完整候选排名。

### Related Technologies

workload key、autotuning

</details>

## Research Question 2 · 配置表出现缺行应如何处理？

<details>
<summary>参考思路与答案</summary>

### Hints

等待所有可用候选产生一个结果。

### Reference Answer

当前目标约定四种配置对每形状完整。先确认程序成功与检查信息，再重新收集。

### Further Discussion

扩大搜索时可显式保存失败及被排除条件。

### Experiment Design

分别用空列、缺行与重复行的测试输入检验选择器。

### Related Technologies

fail-fast、data validation

</details>

## Research Question 3 · 怎样解释第二快只差 1%？

<details>
<summary>参考思路与答案</summary>

### Hints

比较观察差距和重复实验波动。

### Reference Answer

保存两项中位、原始样本及运行环境。如果差距与波动接近，应延长实验或保留并列结论。

### Further Discussion

运行顺序和 GPU 温度可能造成偏差。

### Experiment Design

固定目标形状，交换次序重跑两候选。

### Related Technologies

timing noise、repeated trials

</details>

## Research Question 4 · 能否把最快 kernel 的参数写进固定全局默认值？

<details>
<summary>参考思路与答案</summary>

### Hints

想一想部署时实际 shape 的分布。

### Reference Answer

可用代表性多形状比较，然后按目标延迟、吞吐与分布做取舍或保存多配置。

### Further Discussion

阅读缓存 key、版本与回退条件。

### Experiment Design

用四组候选结果为两个不同的请求分布比较策略。

### Related Technologies

tuning cache、shape distribution

</details>

## Research Question 5 · 如何从少量候选扩展到更大的搜索空间？

<details>
<summary>参考思路与答案</summary>

### Hints

每个候选都有编译和验证开销。

### Reference Answer

先用线程数、共享内存和对齐条件筛掉不合法参数，再对幸存者逐组检查与测时。

### Further Discussion

理论限制无法完全预报最优，还需保留实验。

### Experiment Design

设计一张候选资源表，记录每次筛选的可验理由。

### Related Technologies

candidate pruning、occupancy

</details>
