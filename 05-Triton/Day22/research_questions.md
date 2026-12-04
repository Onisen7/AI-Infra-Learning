# Day 22 · 研究问题

先写预测和可证伪的测量，再展开答案。

## Research Question 1 · 为什么 program_id 和 offset 是不同层次？

<details>
<summary>参考思路与答案</summary>

### Hints

分清 grid 的块编号与块内位置向量。

### Reference Answer

program_id 给块基址，arange 给该实例并行处理的逻辑位置，两者相加给完整指针偏移。

### Further Discussion

实际 lane 和硬件 warp 由编译器布局决定。

### Experiment Design

画 N=10、BLOCK=8 的 offsets 和 mask。

### Related Technologies

Triton SPMD、CUDA grid

</details>

## Research Question 2 · 如果漏写 store mask，数值检查为什么可能通过？

<details>
<summary>参考思路与答案</summary>

### Hints

逻辑视图外还有 guard 区间。

### Reference Answer

有效 N 项可能依然正确，可是无效 lane 会改到 guard 或内存外。单看有效结果漏报问题。

### Further Discussion

加载 mask 或 padding 也应结合 buffer 边界单独验收。

### Experiment Design

CPU 先比较有 mask 与无 mask 的改动范围，再用真实 GPU guard 检查。

### Related Technologies

masked store、boundary tests

</details>

## Research Question 3 · BLOCK 变大一定更快吗？

<details>
<summary>参考思路与答案</summary>

### Hints

考虑并行实例数量和尾部无效比例。

### Reference Answer

变大会减少 program 数，也可改变单实例资源和尾部执行比例。小 N 可能受启动时间主导。

### Further Discussion

不同设备与布局会改变最优参数。

### Experiment Design

比较 BLOCK=256/1024 及两种 N，记录两个指标。

### Related Technologies

program block、GPU throughput

</details>

## Research Question 4 · 怎样保证和 PyTorch 对照的操作一致？

<details>
<summary>参考思路与答案</summary>

### Hints

检查算术、输入、dtype 与分配。

### Reference Answer

两者运行同一个加数、输入与输出 dtype，均预分配输出、GPU 数据常驻，再校验。

### Further Discussion

这仍是两种实现的吞吐，不是编译器单因素实验。

### Experiment Design

记录版本、shape、基线 API 和事件时间。

### Related Technologies

PyTorch CUDA、steady state

</details>

## Research Question 5 · 为什么在 kernel bench 前要区分编译冷启动？

<details>
<summary>参考思路与答案</summary>

### Hints

首次运行会进行 JIT。

### Reference Answer

首次调用可能触发编译和模块加载。预热后的设备计时用于稳态，冷启动可另用端到端墙钟。

### Further Discussion

两类指标对应不同交付场景。

### Experiment Design

同进程多次运行与新进程首跑分开记录。

### Related Technologies

JIT cache、cold start

</details>
