# Day 4 · 开放性研究问题

先写下自己的解释和一个可以证伪它的对照实验，再展开参考答案。

## Research Question 1 · 为什么把 barrier 放进 `if (i < N)` 在最后一个块会有问题？

<details>
<summary>参考思路与答案</summary>

### Hints

画出 N=B+1 时第二个块各线程到达的程序位置。

### Reference Answer

只有一个线程满足条件，其余线程仍在执行但没有在同一位置参加块级同步。正确做法是保护全局访问并初始化所有被消费的共享槽，然后让整个块到达 barrier。

### Further Discussion

区别线程提前结束、线程走不同分支与消费了未写共享数据。单次输出正确不足以证明同步合法。

### Experiment Design

保持正确版本为基线，用 N=127、128、129 跑独立对照。若在单独的教学实验中构造坏版本，用 synccheck 并限制运行时间，同时对照 CPU oracle。

### Related Technologies

Control-flow divergence、CUDA barrier、Compute Sanitizer。

</details>

## Research Question 2 · 为什么右 halo 应从原始输入读取，不能默认从相邻 block 的共享 tile 取？

<details>
<summary>参考思路与答案</summary>

### Hints

列出 shared memory 的作用域，并画出两个块执行顺序颠倒的情况。

### Reference Answer

相邻 block 拥有不同的共享数组，而且可能以任意顺序执行。对于固定的只读输入，每个块可直接加载自己需要的两个 halo；对依赖上一轮输出的算法，可在不同 kernel 阶段交换数据。

### Further Discussion

对多轮 stencil，比较分 kernel 和在每个块中做多步但加载更宽 halo 的代价。

### Experiment Design

用仅块边界附近非零的输入，对拍 N=B+1 与 N=2B+1，确认跨块邻居来自原始输入。进阶再用两个独立 kernel 验证多轮结果。

### Related Technologies

Halo exchange、Jacobi stencil、Kernel ordering。

</details>

## Research Question 3 · 全局读取从约 3N 减少到约 N，为什么也可能更慢？

<details>
<summary>参考思路与答案</summary>

### Hints

列出朴素版本命中缓存与 tiled 版本多出的工作。

### Reference Answer

源码读取次数不等于 DRAM 事务数。朴素版的邻居访问可能命中 L1/L2。tiled 版增加共享加载、存储和 barrier，也消耗片上资源。小规模或缓存命中率高时，负担可能超过节省。

### Further Discussion

观察 working set、block size 与 occupancy 对结果的共同影响。

### Experiment Design

固定输入与 block size，分别测小 N 和大 N，先检查输出，再比较中位时间、L1/L2 和 DRAM 流量。

### Related Technologies

Cache reuse、Occupancy、Memory Workload Analysis。

</details>

## Research Question 4 · 除了 32 和 33，pitch=34 或 36 还有多少路 bank 冲突？

<details>
<summary>参考思路与答案</summary>

### Hints

把 lane 到 bank 的线性函数写出来，并找重复周期。

### Reference Answer

对于 32 个都活跃且读不同字的 lane，bank 号为 `(lane*pitch+col)%32`。可访问 bank 数是 `32/gcd(pitch,32)`，每 bank 收到 `gcd(pitch,32)` 个不同字。pitch=34 和 36 分别预测 2 路和 4 路。

### Further Discussion

模型的前提包括标量 FP32、每 lane 一字以及完整 warp。向量指令与部分活跃 lane 需要按实际请求分解。

### Experiment Design

用 CPU 的 `bank_load_ways` 校验 pitch 31–36，再在匹配布局的转置 kernel 中单独记录 shared load 指标。

### Related Technologies

Modulo arithmetic、Wavefronts、Shared memory layouts。

</details>

## Research Question 5 · 单个 warp 内的交换一定需要 `__syncthreads()` 吗？

<details>
<summary>参考思路与答案</summary>

### Hints

先找生产者、消费者及参与掩码，再选同步原语。

### Reference Answer

若所有通信都限制在同一个 warp 的一组参加线程中，可按 CUDA 语义用 `__syncwarp(mask)` 同步其内存访问，或用 warp shuffle 直接交换寄存器值。本课跨 warp 的相邻访问需要覆盖全块。

### Further Discussion

解释 independent thread scheduling 下为何不能用“同一 warp 必然锁步”证明内存顺序。

### Experiment Design

逐个标记 B=128 时 i=31、63、95 的邻域由哪个 warp 生产。设计仅依赖同一 warp 的对照案例，先验正再比较开销。

### Related Technologies

`__syncwarp()`、Warp Shuffle、Independent Thread Scheduling。

</details>

## Research Question 6 · 循环复用 shared tile 时，为什么可能还需要第二次同步？

<details>
<summary>参考思路与答案</summary>

### Hints

画出一个快 warp 开始下一次写，而慢 warp 仍在读取上一轮的时间线。

### Reference Answer

第一次 barrier 建立写完成后再读的顺序。若循环中要覆盖同一槽，还需要保证这一轮的消费者读取结束，生产者才能写下一轮。双缓冲可改变覆盖时点，但仍需证明复用安全。

### Further Discussion

比较额外 barrier、双缓冲和异步拷贝对流水执行与 shared memory 用量的影响。

### Experiment Design

实现循环读取两个稳定输入块并对照 CPU。保持正确版本，使用 racecheck 检查读写危险，比较缓冲方案的循环占用。

### Related Technologies

Read-after-write、Write-after-read、Double buffering。

</details>
