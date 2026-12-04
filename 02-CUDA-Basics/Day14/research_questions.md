# Day 14 · 研究问题

先写预测和可证伪的测量，再展开答案。

## Research Question 1 · 为什么错误可能由后续 CUDA API 报告？

<details>
<summary>参考思路与答案</summary>

### Hints

考虑 device 与调用线程的时间线。

### Reference Answer

异步 kernel 的执行错误可能在调用返回后才产生，之后的同步或其他运行时调用会暴露错误。

### Further Discussion

每个阶段后尽早检查，有助于避免后续 API 的错误位置掩盖原故障。

### Experiment Design

在独立进程运行已知失败的用例并标注报错发生阶段。

### Related Technologies

CUDA 错误传播、进程隔离

</details>

## Research Question 2 · 为什么要让 sanitizer 采用非零退出码？

<details>
<summary>参考思路与答案</summary>

### Hints

验收怎样知道日志中的错误需要停下来？

### Reference Answer

明确设置异常退出可以让上层执行器正确传播检测失败，并保存该次运行日志。

### Further Discussion

工具捕获与原始 benchmark 应分别保存。

### Experiment Design

在已知正确示例运行 memcheck，确认退出状态和日志检查。

### Related Technologies

Compute Sanitizer、进程退出状态

</details>

## Research Question 3 · 如何设计一个输入同时覆盖二维尾块和行距？

<details>
<summary>参考思路与答案</summary>

### Hints

从两个方向分别避开 block 的整倍数。

### Reference Answer

用逻辑宽高均非 block 倍数、物理行距额外加若干元素的矩形，填充哨兵并检查所有有效值和 padding。

### Further Discussion

GPU 满跑通过之后仍可缩小形状得到易手推的调试用例。

### Experiment Design

对 Day 11 更换形状与 stride，每轮记录守卫和逻辑元素。

### Related Technologies

CUDA grid、stride、哨兵

</details>

## Research Question 4 · 怎样锁定可重复测量所需的证据？

<details>
<summary>参考思路与答案</summary>

### Hints

将结论倒推到复现实验所需材料。

### Reference Answer

保存当时 SHA、输入和参数、编译器与硬件、准确命令和原始结果。用计时窗口语义判断可比较性。

### Further Discussion

温控或设备共用可引入额外波动。

### Experiment Design

选择 Day 13 并连续独立跑两份结果，观察四组中位数及变化范围。

### Related Technologies

benchmark schema、统计波动

</details>

## Research Question 5 · 先看 profiler 还是先看正常运行的性能？

<details>
<summary>参考思路与答案</summary>

### Hints

关注探针会改变什么。

### Reference Answer

先建立正常运行的性能分布，再用设备时间线定位原因。用与原假设相关的时间区间结构说明重叠或空隙。

### Further Discussion

时间线证据适用于捕获运行，需和普通测量分开陈述。

### Experiment Design

对同一版本保存普通两次 CSV 与一次 nsys 捕获。

### Related Technologies

Nsight Systems、profiling overhead

</details>
