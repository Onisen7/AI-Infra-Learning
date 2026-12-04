# Day 6 · 开放性研究问题

先写出预测与实验条件，完成后再展开答案。

## Research Question 1 · 为什么每轮只有一半线程做加法，仍要全块同步？

<details>
<summary>参考思路与答案</summary>

### Hints

画出第二轮读取的共享槽。

### Reference Answer

本轮的加法生产下一轮的输入。barrier 让新值在下一轮之前可见，每个块线程按同一同步顺序参加。

### Further Discussion

比较完整块与仅剩一个有效输入的尾块。

### Experiment Design

在 CPU 逐轮打印 B=8 的槽值。在 GPU 只运行正确实现，用 synccheck 检查 B=128 的实际路径。

### Related Technologies

Shared memory、Barrier

</details>

## Research Question 2 · 非整块和空输入如何定义结果？

<details>
<summary>参考思路与答案</summary>

### Hints

找与任意元素相加后原值不变的值。

### Reference Answer

空槽填 0，真实尾部仍按规则读取。空向量的数学和为 0，CPU 没有 partial；GPU 包装器可在主机处理后跳过 launch。

### Further Discussion

延伸到乘积与最大值，寻找对应单位元。

### Experiment Design

扫 N=0、1、127、128、129，比较 partial 与独立分块参考。GPU 只运行支持的正 N 用例。

### Related Technologies

Monoid、Padding

</details>

## Research Question 3 · 树形顺序是否总比串行求和更准？

<details>
<summary>参考思路与答案</summary>

### Hints

先改变大数与小数的排布。

### Reference Answer

两者都舍入，误差取决于次序和输入分布。本课反例中树保留了 1，也可以重排出树先丢小数的输入。

### Further Discussion

比较更高精度累加、补偿求和与固定重现顺序。

### Experiment Design

对同批分布分别随机重排，记录串行、分块和 math.fsum 的误差，避免近零时使用不稳定的相对误差。

### Related Technologies

IEEE 754、Compensated summation

</details>

## Research Question 4 · 只检查整个数组的和，为什么会遗漏错误？

<details>
<summary>参考思路与答案</summary>

### Hints

考虑两个 partial 分别偏大和偏小。

### Reference Answer

偏差符号相反时总和可能吻合，独立逐块对照能定位一块内部的越界或覆盖。

### Further Discussion

比较分块 GPU 结果与 CPU 前缀和构造的参考。

### Experiment Design

用 CPU 测试人为给两个 partial 分别加减 1，对比总和验证与逐项验证的结果。

### Related Technologies

测试 oracle、数据完整性

</details>

## Research Question 5 · 怎样把 CPU 合并也搬到 GPU？

<details>
<summary>参考思路与答案</summary>

### Hints

一轮的 partial 可作为下一轮输入。

### Reference Answer

用交替缓冲反复启动，直到只剩一个元素。同一 stream 保证各轮有序。每轮都为新的长度计算 ceil grid。

### Further Discussion

比较多次 launch 与每块原子写全局和的收益、顺序和争用。

### Experiment Design

挑 N=1003 与 N=1048576，验证多轮结果，并分别测设备工作与 H2D/D2H。

### Related Technologies

Hierarchical reduction、CUB

</details>
