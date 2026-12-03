# Day 15 · 研究问题

先写预测和可证伪的测量，再展开答案。

## Research Question 1 · 为什么改变 x 所对应的坐标会改变访存模式？

<details>
<summary>参考思路与答案</summary>

### Hints

固定内积循环中的 p，追踪相邻 lane。

### Reference Answer

x 代表列时，邻居读 B[p,n] 的相邻地址并写 C 的相邻地址。x 代表行时，相邻行可跨行距访问。

### Further Discussion

还需考虑一个 warp 是否跨多行，以及重复地址广播。

### Experiment Design

用相同 shape 对拍后调整映射，测时并观察 global memory sectors。

### Related Technologies

CUDA coalescing、row-major

</details>

## Research Question 2 · 为什么可选 cuBLAS 会交换 A 与 B？

<details>
<summary>参考思路与答案</summary>

### Hints

将相同一维内存按列主序解释。

### Reference Answer

原 B 被视为 Bᵀ，原 A 被视为 Aᵀ，Cᵀ=BᵀAᵀ 保证内存里的结果一致。使用正确 leading dimensions。

### Further Discussion

方阵有时难以暴露维度错置的错误。

### Experiment Design

先在 1×23×5 上手推三种矩阵行距，再跑非方阵对拍。

### Related Technologies

cuBLAS、leading dimension

</details>

## Research Question 3 · 为何不同累计顺序的输出误差可能受 K 影响？

<details>
<summary>参考思路与答案</summary>

### Hints

浮点舍入会在每步乘加积累。

### Reference Answer

对固定输入，更多项通常要求把累计误差和 Σ|aᵢbᵢ| 一起考虑。相消时结果很小，简单相对误差失去稳定性。

### Further Discussion

通过 sum of magnitudes 可解释较保守的容差。

### Experiment Design

扫描 K 并生成同号与交错符号输入，对比 double 参考及误差。

### Related Technologies

FP32、FMA、数值误差

</details>

## Research Question 4 · 怎样解释大矩阵和小矩阵 GFLOP/s 的不同？

<details>
<summary>参考思路与答案</summary>

### Hints

检查 FLOP 数、GPU 利用率和固定开销。

### Reference Answer

小矩阵每次调用工作量较少，可能填不满设备。大矩阵能增加并行度，但也可能出现新的内存瓶颈。

### Further Discussion

一个指标需搭配总时间和形状解释。

### Experiment Design

固定 16×16 线程块，记录三组 M/N/K 和七轮中位数。

### Related Technologies

kernel launch、occupancy

</details>

## Research Question 5 · 源代码读取次数能否直接作为 DRAM 流量？

<details>
<summary>参考思路与答案</summary>

### Hints

同一输入会被多个线程访问。

### Reference Answer

不能直接等同。访问同一 cache line、广播、缓存命中和合并事务会影响硬件请求。

### Further Discussion

在报告里给估算注明层次和理想假设。

### Experiment Design

比较理论请求数并用 Nsight Compute 记录本设备可读的内存计数器。

### Related Technologies

L1/L2、DRAM、Nsight Compute

</details>
