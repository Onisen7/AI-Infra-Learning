# Day 12 · 研究问题

先写预测和可证伪的测量，再展开答案。

## Research Question 1 · 为什么不能让任意一个块等其他块写完 partial？

<details>
<summary>参考思路与答案</summary>

### Hints

思考并非所有块同时驻留。

### Reference Answer

块 barrier 只保证本块。不同块没有默认运行顺序，同一 stream 的下一次 kernel 是这里的全局阶段边界。

### Further Discussion

比较 cooperative launch 的约束。

### Experiment Design

CPU 模型按不同块顺序生成 partial，用相同第二段合并。

### Related Technologies

Streams、Kernel synchronization

</details>

## Research Question 2 · 第二段为什么要做 strided loop？

<details>
<summary>参考思路与答案</summary>

### Hints

比较 N=16384 与 16385。

### Reference Answer

第一段 partial 数可能超过第二段的 128 线程。第 t 个线程必须读 t、t+128 等，才能覆盖所有输入。

### Further Discussion

观察何时需要递归的多块尾段。

### Experiment Design

验证只有 partial[128] 非零的用例，再对照两段结果。

### Related Technologies

Grid-stride loops、Hierarchical reductions

</details>

## Research Question 3 · 尾部没有输入的 lane 为什么仍参加 shuffle？

<details>
<summary>参考思路与答案</summary>

### Hints

观察完整掩码的参与要求。

### Reference Answer

程序给无效输入 0 并使整个 warp 执行 shuffle。完整掩码描述参与线程，输入有效性由零值补齐处理。

### Further Discussion

对比变动参与掩码时每个被读取源 lane 的有效性。

### Experiment Design

分别测只有一个 partial 和 129 个 partial，并核对每次 shuffle 的所有参与 lane。

### Related Technologies

Warp shuffle、Mask semantics

</details>

## Research Question 4 · 共享树和 shuffle 收尾有哪些性能变量？

<details>
<summary>参考思路与答案</summary>

### Hints

统计共享槽、barrier、shuffle 指令和 launch 数。

### Reference Answer

第一段及两次 launch 一致，后段共享槽与同步、数据重排指令不同。两段总计时也包括可能主导的第一段。

### Further Discussion

单独测第二段时保持同一组已驻留的 partial。

### Experiment Design

先端到设备链测两版，再用 profiler 观察第二段的时间线和指令。

### Related Technologies

CTA barrier、Source Counters

</details>

## Research Question 5 · 整数夹具相同是否说明浮点输出总是按位相同？

<details>
<summary>参考思路与答案</summary>

### Hints

画出两种合并括号顺序。

### Reference Answer

小整数可精确表示，两种路径的精确对比成立。一般输入会受加法次序和舍入影响。

### Further Discussion

对比误差、重复性和带宽。

### Experiment Design

用 Day 6 的高动态范围数据比较参考 fsum，分别记录绝对误差和固定容差。

### Related Technologies

IEEE 754、Reduction ordering

</details>
