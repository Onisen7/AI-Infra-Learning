# Day 1 · 开放性研究问题

先记录自己的假设和推导，再展开思路及答案。

## Research Question 1 · 为什么 CUDA Core 数量不能直接与 CPU Core 数量比较？

<details>
<summary>参考思路与答案</summary>

### Hints

分别列出 CPU core 与 GPU SM 的职责，找出 CUDA Core 所处的层次。

### Reference Answer

CPU core 通常包括取指、预测、乱序、缓存接口及多个执行端口。CUDA Core 在产品规格中通常指 GPU SM 内某类标量执行通道，受 warp 指令发射和共享资源约束。用数量比估算速度会忽略设备运行频率、指令类型、并行度和供数能力。

### Further Discussion

用设备规格核对不同精度下的每周期吞吐和实际指令配比，比较工作负载而非名称。

### Experiment Design

同一设备比较一条依赖链和大量独立 FP32 工作。控制 CPU 线程数并分别报告吞吐、端到端延迟与 GPU 事件时间。

### Related Technologies

SM、SIMD/SIMT、Tensor Core、Roofline。

</details>

## Research Question 2 · 如果 GPU 算力提升十倍但显存带宽不变，Vector Add 能否加速十倍？

<details>
<summary>参考思路与答案</summary>

### Hints

先推导每元素所需 FLOP 和字节数。

### Reference Answer

FP32 向量加法每元素 1 FLOP、12 B 逻辑流量。当大向量已受 DRAM 带宽限制，固定带宽使 BW×AI 上界基本不变。小向量可能受启动限制，缓存驻留场景则要使用实际对应的层级。

### Further Discussion

比较逻辑流量和 DRAM traffic，验证哪一层决定上界。

### Experiment Design

扫 N 并用 profiler 记录 DRAM 吞吐与 kernel 时间。比较设备时控制流量、数据布局、精度和计时边界。

### Related Technologies

Arithmetic Intensity、Roofline、内存层级。

</details>

## Research Question 3 · 为什么矩阵乘法通常比复杂 Python 对象处理更适合 GPU？

<details>
<summary>参考思路与答案</summary>

### Hints

比较地址连续性、操作是否可批处理、数据复用和控制路径。

### Reference Answer

稠密矩阵来自规则缓冲区，多个输出可并行，tiling 让同一批输入重复使用。Python 对象常需解释器派发、指针追踪和动态检查，数据分散、控制路径不规则，还有序列化成本。

### Further Discussion

把对象属性重排为列式数组，再评估哪些步骤适合批处理。

### Experiment Design

对同一数值任务比较对象循环、列式 NumPy 和 GPU 张量；另测矩阵乘法。记录转换成本与设备驻留时间。

### Related Technologies

GEMM tiling、AoS/SoA、Tensor Core、PyTorch。

</details>

## Research Question 4 · 为什么增大 Batch Size 可能提高推理吞吐量，却不一定降低单用户延迟？

<details>
<summary>参考思路与答案</summary>

### Hints

把单请求时间分成排队、批次执行和返回阶段。

### Reference Answer

较大的批次可提高空间利用率或摊薄固定开销，单位时间完成更多请求。单个请求可能等待凑批，批时间本身也可能增长。延迟还与模型、序列长度和到达率有关。

### Further Discussion

区分吞吐、首 token 延迟、每 token 时间及尾延迟。

### Experiment Design

固定到达轨迹和输入长度分布，扫描批量上限，测 requests/s、TTFT p50/p95 和端到端 p95。

### Related Technologies

Continuous batching、vLLM、SGLang。

</details>

## Research Question 5 · 算子融合为什么可能增加寄存器压力、降低 Occupancy，甚至导致性能退化？

<details>
<summary>参考思路与答案</summary>

### Hints

跟踪哪些中间值必须同时活跃。

### Reference Answer

融合减少中间张量访存和启动。合并后的 kernel 可能让更多值同时活跃，增加寄存器配额，让每 SM 驻留更少 warp，或发生 spill。若丢失的延迟隐藏和新增流量超过节省，时间会增加。

### Further Discussion

比较融合边界、tile size 和寄存器使用量，找到形状相关的拐点。

### Experiment Design

对照分离和融合版本并验证输出，记录 ptxas 寄存器、spill、理论/实际 occupancy、流量与耗时。

### Related Technologies

Triton fusion、寄存器分配、Nsight Compute。

</details>
