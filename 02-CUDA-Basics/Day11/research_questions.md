# Day 11 · 研究问题

先写预测和可证伪的测量，再展开答案。

## Research Question 1 · 同样都是 8N B 逻辑传输，两版为什么可能耗时不同？

<details>
<summary>参考思路与答案</summary>

### Hints

分别画一个 warp 的读取和写回地址。

### Reference Answer

逻辑字节固定，但跨行步幅、对齐和缓存会改变 sector 请求与 DRAM 行为。两个版本把这些代价分配到读取或写回。

### Further Discussion

比较缓存对跨步读与跨步写的影响。

### Experiment Design

固定矩阵和 block，逐项对拍并采集 read/write sectors 与 event 时间。

### Related Technologies

Coalescing、Nsight Compute

</details>

## Research Question 2 · block.x=16 与 32 如何改变 warp 的地址分布？

<details>
<summary>参考思路与答案</summary>

### Hints

x 优先线性化，计算同一个 warp 覆盖几行线程。

### Reference Answer

16×8 时通常跨两个线程行；32×8 时一个 warp 正好占一个线程行。A/T 的 ld 决定跨行边界的字节间隔。

### Further Discussion

观察尾块和行首不能对齐到 32 B 时的变化。

### Experiment Design

测试 73×130 和更大的矩形，记录两种布局各自有效线程及 sector 计数。

### Related Technologies

Warp layout、Leading dimension

</details>

## Research Question 3 · 如何证实输出是转置而非复制或被静默越界？

<details>
<summary>参考思路与答案</summary>

### Hints

使用非方阵和可追踪的唯一值。

### Reference Answer

根据交换后的 shape 建立独立 oracle，验证每个逻辑槽、行尾 padding 和末尾守卫。两次转置应恢复输入逻辑数据。

### Further Discussion

加入 1×N 与 N×1，检查维度换转。

### Experiment Design

本地构造 3×5，以及双方向尾块的 73×130，分别用两版和两组 block 对拍。

### Related Technologies

Test oracle、Boundary conditions

</details>

## Research Question 4 · 如何让全球读写都倾向连续？

<details>
<summary>参考思路与答案</summary>

### Hints

想象把读取和写回的线程映射分成两阶段。

### Reference Answer

先对公共 tile 连续读取，再用 shared memory 重排、同步后连续写回。需要分别处理两个维度的边界与 bank conflict。

### Further Discussion

比较 32×32 与 32×33 共享数组的物理 stride。

### Experiment Design

在当前两版验证完成后，独立增加 tiled 版本。保持输入、形状和计时边界，比较三版。

### Related Technologies

Shared memory、Bank padding

</details>

## Research Question 5 · 为什么选择哪一边连续取决于后续流水？

<details>
<summary>参考思路与答案</summary>

### Hints

考虑转置的输出还会被谁使用。

### Reference Answer

最短转置时间可能不等于整段流水最短。padding、缓存驻留和下游 layout 都影响端到端成本。

### Further Discussion

比较显式物理转置和仅改变张量视图的方案。

### Experiment Design

加入一个消费转置结果的逐元素 kernel，记录转置及后序共同时间和正确性。

### Related Technologies

Tensor strides、Layout propagation

</details>
