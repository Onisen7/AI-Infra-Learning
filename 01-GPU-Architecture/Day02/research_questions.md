# Day 2 · 开放性研究问题

先记录自己的假设和推导，再展开思路及答案。

## Research Question 1 · 为什么 Block Size 通常选择 32 的整数倍？

<details>
<summary>参考思路与答案</summary>

### Hints

画出 31、32、33 个线程分别占几个 warp slot。

### Reference Answer

每个普通 CUDA warp 容纳 32 个线程，块按 warp 对齐。33 个线程占两个 warp，第二个 warp 只用一个 lane，可能降低发射及访存效率。工作形状和资源约束也会影响最终最佳值。

### Further Discussion

检查硬件事务大小、访问对齐和资源分配粒度如何叠加。

### Experiment Design

固定 N 跑 --warp-boundaries。比较近邻 block 的时间、有效带宽和 active threads per warp。

### Related Technologies

Warp、SIMT、Coalescing。

</details>

## Research Question 2 · 为什么不能总是选择最大 Block Size？

<details>
<summary>参考思路与答案</summary>

### Hints

列出驻留块数的资源瓶颈，再看 grid 尾部。

### Reference Answer

大 block 消耗更多一次性线程和寄存器等资源，减少同时驻留块数，有时因资源超限不能启动。块太大还会降低负载均衡灵活性，小 N 可能只覆盖少量 SM。

### Further Discussion

同一 workload 搜索 block、每线程元素数和 tile 参数。

### Experiment Design

用同一 N 对比七个大小，再用 --sweep 比较不同 N，观察 active blocks/SM、grid 大小和时间。

### Related Technologies

Launch bounds、SM 资源、Tail effects。

</details>

## Research Question 3 · 为什么 Occupancy 达到 100% 时，GPU 仍可能很慢？

<details>
<summary>参考思路与答案</summary>

### Hints

分别考虑活跃、就绪和已发射状态。

### Reference Answer

驻留 warp 可能一起等待内存、同步或依赖，也可能争夺执行管线。分歧及不规则访存会浪费部分资源，因此理论驻留容量与完成工作速度之间没有一一对应关系。

### Further Discussion

理论和实际 occupancy 分别与 issue、stall、带宽对照。

### Experiment Design

保持块配置相同，把连续访问改为等工作量的不连续访问。记录耗时、带宽与 stall 原因。

### Related Technologies

Achieved Occupancy、Scoreboard、Nsight Compute。

</details>

## Research Question 4 · 为什么普通 CUDA Block 的执行顺序不能被默认假定？

<details>
<summary>参考思路与答案</summary>

### Hints

想象低 ID 块仍在等资源，而更高 ID 块已经运行。

### Reference Answer

普通 block 的语义允许任何顺序地独立执行，由资源可用性和硬件调度决定。如果块自旋等待另一块，后者可能尚未驻留，可能阻塞进展。跨块阶段可用同一 stream 的后续 kernel 显式排序。

### Further Discussion

对照 cooperative launch 的设备和并发驻留条件。

### Experiment Design

用原子计数记录多个独立块到达观测点的顺序，重复改变规模。即使观测稳定也只代表该次实现。

### Related Technologies

CUDA Streams、Cooperative Groups、内存序。

</details>

## Research Question 5 · GPU 能否通过无限增加逻辑线程隐藏所有延迟？

<details>
<summary>参考思路与答案</summary>

### Hints

区分逻辑网格、实际驻留和就绪线程。

### Reference Answer

更多块能补充工作到 SM，但同时驻留的 warp 数有硬件上限。带宽饱和、依赖链、同步与不具备独立工作时，增加线程无法消除等待。

### Further Discussion

比较线程级与指令级并行，观察带宽边界何时主导。

### Experiment Design

固定总工作，用 grid-stride loop 扫描 grid 大小，测耗时平台、DRAM 指标与可发射 warp 数。

### Related Technologies

Latency Hiding、Instruction-level Parallelism。

</details>

## Research Question 6 · AI Compiler 如何自动选择较优的 Block Size？

<details>
<summary>参考思路与答案</summary>

### Hints

先过滤非法候选，再定义测量目标及缓存键。

### Reference Answer

编译器可按目标设备、数据类型、形状和资源限制生成合法调度，过滤错误结果并用测量或代价模型选择。通常用形状族与硬件信息缓存选项，复用时还要对照版本和运行条件。

### Further Discussion

研究搜索预算、编译成本和形状动态变化时的泛化。

### Experiment Design

对每个 N 重复不同 Block Size，并交替候选顺序，对比自动选择、固定默认及验证样本的时间。

### Related Technologies

Triton autotune、TVM MetaSchedule、代价模型。

</details>

## Research Question 7 · 增加寄存器使用量究竟是优化还是退化？

<details>
<summary>参考思路与答案</summary>

### Hints

同时追踪复用、spill 和驻留 warp。

### Reference Answer

更大寄存器预算可能保留中间值、避免 spill、增加指令级并行，也可能减少驻留块。收益取决于瓶颈。强行限制寄存器数可能通过 spill 增加内存流量。

### Further Discussion

看不同 tile 的活跃区间，比较寄存器分配粒度。

### Experiment Design

保持算法和正确性检查，改变每线程工作量或编译器寄存器上限，记录 ptxas 报告、occupancy、local traffic 和耗时。

### Related Technologies

寄存器分配、Register Tiling、PTX、SASS。

</details>
