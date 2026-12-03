# Day 7 · 开放性研究问题

先写出预测与实验条件，完成后再展开答案。

## Research Question 1 · 两版算法如何证明输出相同？

<details>
<summary>参考思路与答案</summary>

### Hints

展开一个元素的中间变量。

### Reference Answer

分离按 (a+10)、加 b、ReLU 顺序执行，融合保持同一操作次序；两版交给同一块级树。这样只改变存储和发起结构。

### Further Discussion

采用非整数值后也要注意编译器浮点选项。

### Experiment Design

覆盖负值、刚好过零、奇数 N 和两个块的尾部，并检查逐块 partial。

### Related Technologies

Operator fusion、浮点语义

</details>

## Research Question 2 · 融合减少的逻辑流量会都反映在 DRAM 吗？

<details>
<summary>参考思路与答案</summary>

### Hints

查看中间 scratch 是否可能仍在 L2。

### Reference Answer

逻辑读写次数显著改变，但 cache 可以减少 DRAM 流量。Profiler 应分别看内存层级和取样条件。

### Further Discussion

扫描工作集跨越 L2 容量前后的趋势。

### Experiment Design

两版固定 N，对照 DRAM bytes、L2 流量与事件时间，再扩大 N 重复。

### Related Technologies

L2 cache、Roofline

</details>

## Research Question 3 · 分离版的 Zip 与 ReLU 为什么可写入原 scratch？

<details>
<summary>参考思路与答案</summary>

### Hints

每个输出是否依赖其他线程写的槽？

### Reference Answer

两者的下标一一对应，本线程先读自身槽再写回，其他线程不读该槽。同一 stream 排定相邻 kernel 的顺序。

### Further Discussion

改成 stencil 或 permutation 后重新证明地址依赖。

### Experiment Design

将 CPU 输入改为差异很大的相邻值，再对照本元素与相邻元素的输出。

### Related Technologies

原地算子、数据依赖

</details>

## Research Question 4 · 如何识别是发起开销还是内存瓶颈？

<details>
<summary>参考思路与答案</summary>

### Hints

先比较小 N，再扫描大 N。

### Reference Answer

小 N 下四个 launch 的固定开销可能占主导。增大 N 后结合实际字节、缓存命中及时间趋势判断。

### Further Discussion

测量无 profiler 的事件时延，并把 trace 看成独立证据。

### Experiment Design

在同一 GPU 记录 N=1003 与大 N 的时间，同时用 CUDA trace 观察 launch 数及间隔。

### Related Technologies

CUDA Events、Nsight Systems

</details>

## Research Question 5 · 融合后为什么资源占用可能改变？

<details>
<summary>参考思路与答案</summary>

### Hints

统计每个线程要同时保留哪些值。

### Reference Answer

合并计算可能新增活跃值、寄存器用量或者共享资源需求，从而改变占用率。是否变慢由实际 kernel 证据决定。

### Further Discussion

试验更宽 block 或更长计算链，观察资源上限。

### Experiment Design

用 nvcc 报告对照两个 kernel 的寄存器数，结合 occupancy 与重复计时。

### Related Technologies

Occupancy、Register pressure

</details>
