# Day 18 · 研究问题

先写预测和可证伪的测量，再展开答案。

## Research Question 1 · 为什么偏移一个元素会多覆盖一个 sector？

<details>
<summary>参考思路与答案</summary>

### Hints

把字节地址除以 32 取整。

### Reference Answer

最后一个地址由 124 移到 128，落入新 sector，起始地址仍在首个 sector。

### Further Discussion

相邻 warp 有共享的 sector，cache 可能减少额外流量。

### Experiment Design

对偏移 0 到 7 计算单 warp sector，真 GPU 测对照。

### Related Technologies

coalescing、sector、cache

</details>

## Research Question 2 · 矩阵 leading dimension 如何限制向量装载？

<details>
<summary>参考思路与答案</summary>

### Hints

把相邻行地址差写成字节。

### Reference Answer

若基址 16 字节对齐且 leading dimension 是四个 FP32 的倍数，则各行起点仍对齐。行内向量也需从四元素倍数起始。

### Further Discussion

尾部完整性应独立判断。

### Experiment Design

比较 leading dimension 31 和 32 的行起点，设计标量回退。

### Related Technologies

row-major、padding

</details>

## Research Question 3 · 怎样控制向量化实验中的网格差异？

<details>
<summary>参考思路与答案</summary>

### Hints

固定每个线程处理相同数量的元素。

### Reference Answer

比较 scalar_group_4 与 vector_float4，两者使用同一每线程逻辑工作量、相同 grid 及对齐地址。

### Further Discussion

编译器可能优化标量组，需检查目标指令。

### Experiment Design

对这两组保存 SASS 与设备时间。

### Related Technologies

vector load、compiler optimization

</details>

## Research Question 4 · 逻辑带宽和实测 DRAM 带宽为何可能差别很大？

<details>
<summary>参考思路与答案</summary>

### Hints

区分用到的元素与硬件事务的量。

### Reference Answer

逻辑带宽包含 N 个输入和输出。实际 DRAM 取决于 cache、重复扇区、写策略和内存系统。

### Further Discussion

stride 增大工作集后应比较多级指标。

### Experiment Design

对比同 N 的 stride1/4，再按同内存占用安排独立对照。

### Related Technologies

effective bandwidth、Nsight Compute

</details>

## Research Question 5 · 为什么尾部不能无条件读取整个 float4？

<details>
<summary>参考思路与答案</summary>

### Hints

检查有效边界与分配边界。

### Reference Answer

最后一组可能只有 1 到 3 个元素，无条件访问会读写逻辑范围外，甚至物理越界。

### Further Discussion

padding 可以给合法向量读取留空间，仍要保持输出规则。

### Experiment Design

用 N=1、4、7、513 与输出守卫验证回退。

### Related Technologies

vector tail、Compute Sanitizer

</details>
