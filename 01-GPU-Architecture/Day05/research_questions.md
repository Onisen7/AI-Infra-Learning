# Day 5 · 开放性研究问题

先写下对条件分布、关键指令和性能的预测，再展开参考思路。

## Research Question 1 · 为什么一个 warp 里只有一个线程走长分支，也可能拖慢其余任务？

<details>
<summary>参考思路与答案</summary>

### Hints

区分多少 lane 参与和该路径需要发出多少指令。

### Reference Answer

只要长路径存在，所需路径体仍需发出。若长路径有 4 个单位成本而短路径有 1 个，31 个 lane 走短路、1 个走长路时，孤立模型利用率是 (31+4)/160。实际时间还取决于重汇合、缓存、其他 warp 的可发射情况。

### Further Discussion

比较少数极重任务与均匀重任务，注意同一 GPU 的 occupancy 和负载均衡。

### Experiment Design

固定任务集合和总路径成本，每 64 或 128 项重新分配重任务的物理槽位。先验证逻辑输出，再对照路径体的源码计数和事件时间。

### Related Technologies

Warp masks、尾延迟、Work compaction。

</details>

## Research Question 2 · 把短 if 手写成三元表达式一定更快吗？

<details>
<summary>参考思路与答案</summary>

### Hints

源码的条件表达式与编译器实际输出分别是什么？

### Reference Answer

两种写法可能编译成相同的机器码，也可能因操作、分支长度和目标架构不同而形成谓词指令、选择或真实跳转。短分支谓词化仍可能占用指令发射槽。

### Further Discussion

比较两个分支都做昂贵计算时提前求值的成本，以及表达式有访存或副作用时的合法性。

### Experiment Design

用同一 nvcc 和目标架构分别编译同语义的 if 与三元形式。核对 PTX、SASS 和输出，再决定是否值得计时。

### Related Technologies

Predication、If-conversion、PTX、SASS。

</details>

## Research Question 3 · 如何区分 warp 分歧与数组尾部导致的低 lane 利用率？

<details>
<summary>参考思路与答案</summary>

### Hints

先计算每个 warp 有多少有效线程，再统计有效线程的分支结果。

### Reference Answer

尾部可能只剩一个活跃 lane，该 warp 内所有有效线程仍可走同一路。分歧要求至少两组有效线程选择不同路径。两者都可能让发出的指令只服务部分 lane。

### Further Discussion

研究 profiler 源码视图中的活跃线程与未被谓词关闭的线程计数。

### Experiment Design

用 N=64、65、129 分别运行 grouped 和 interleaved，单独记录最后一组的计数。比较完整组的标签分支和边界分支。

### Related Technologies

Tail effects、Active masks、Nsight Compute SourceCounters。

</details>

## Research Question 4 · 任务分桶会怎样改变端到端收益？

<details>
<summary>参考思路与答案</summary>

### Hints

把工作拆成分类、重排、kernel、恢复顺序。

### Reference Answer

相同物理访存布局下，分组可能降低 kernel 的路径体开销。重排新增读写、内存和索引工作，也可能影响后续局部性。仅 kernel 提速不能决定完整流水是否收益。

### Further Discussion

考虑输入的重复利用次数和是否允许输出采用新的顺序。

### Experiment Design

测量不分桶和分桶的四个阶段。先对齐语义、同步边界及数据，再从单次调用和多次复用两种场景比较。

### Related Technologies

Bucketing、Stable permutation、End-to-end latency。

</details>

## Research Question 5 · Independent Thread Scheduling 是否免除了 warp 内交换的同步要求？

<details>
<summary>参考思路与答案</summary>

### Hints

回到生产者何时写入、消费者何时能读到的问题。

### Reference Answer

更细粒度的调度不会规定多个线程间的读写顺序。用 shared memory 交换需选择有适当范围和内存语义的同步原语，并保证 mask 指定的线程都按要求参加。块中跨 warp 的交换不能只靠 warp 同步。

### Further Discussion

对照块 barrier、warp barrier、shuffle 和子组集合操作的参与语义。

### Experiment Design

先用 Day 4 的块内交换建立基线，画出每次读写的实际生产者与消费者。仅验证有正确同步的对照，必要时使用 Compute Sanitizer。

### Related Technologies

`__syncwarp()`、Cooperative Groups、Independent Thread Scheduling。

</details>

## Research Question 6 · 为什么奇偶子组归约和按标签重新打包任务是两种办法？

<details>
<summary>参考思路与答案</summary>

### Hints

改变的是参与集合，还是任务与物理 lane 的对应关系？

### Reference Answer

`binary_partition` 在已有父 tile 内建立子组，适合让对应子组各自做集合操作，不会搬动跨 warp 的数据。打包在进入 kernel 前改变任务的物理位置，可以让同类任务共享一个 warp，但需付出移动和索引成本。

### Further Discussion

找出需要保持原始顺序的归约或写回任务，并分析能否兼顾两种方式。

### Experiment Design

用同一数据分别设计子组归约与预分桶归约。对照每个子集的和值、分类开销和带宽；只在结果和计量边界一致时比较。

### Related Technologies

Binary partition、Subgroup collective、Stream compaction。

</details>
