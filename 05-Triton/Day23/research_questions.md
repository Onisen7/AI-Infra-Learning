# Day 23 · 研究问题

先写预测和可证伪的测量，再展开答案。

## Research Question 1 · 两个相同 shape 的张量什么时候有不同 stride？

<details>
<summary>参考思路与答案</summary>

### Hints

考虑转置和有 padding 的切片。

### Reference Answer

shape 定义逻辑大小，stride 描述相邻坐标相差的存储位置。转置交换步长，切片也可引入间隙。

### Further Discussion

调整 stride 不一定发生复制。

### Experiment Design

把 3×2 连续输入转置并手算每项偏移。

### Related Technologies

tensor view、stride

</details>

## Research Question 2 · 如何避免对视图重复加 storage offset？

<details>
<summary>参考思路与答案</summary>

### Hints

区分 backing 基址和张量 data pointer。

### Reference Answer

Python 传入 tensor view 时 kernel 看到的是该视图的首项地址。对这根指针只按逻辑 row/col stride 计算。

### Further Discussion

若接口给的是原始 storage 指针则需显式传 offset。

### Experiment Design

定义有左侧 guard 的视图并检查输出只改有效区域。

### Related Technologies

storage_offset、device pointer

</details>

## Research Question 3 · 布局不同时怎样构造公平对照？

<details>
<summary>参考思路与答案</summary>

### Hints

分辨执行阶段和布局转换阶段。

### Reference Answer

逐元素基线可固定数值、shape、tile 和输出布局，单独改输入布局。布局复制另计端到端。

### Further Discussion

同时改变多个输入时难以归因。

### Experiment Design

测三种布局、两种形状，记录实际 X/Y/out strides。

### Related Technologies

control variables、layout transform

</details>

## Research Question 4 · 二维 mask 为什么使用与运算？

<details>
<summary>参考思路与答案</summary>

### Hints

每个坐标需要两轴都有效。

### Reference Answer

只要 row 或 col 越界指针就不能用于对应张量，必须写为 row_ok & col_ok。

### Further Discussion

行和列都可为越界，哨兵可检测实际写入。

### Experiment Design

选择 9×35 上的第二个 row tile 与第二个 col tile，枚举有效坐标。

### Related Technologies

broadcast mask、tail

</details>

## Research Question 5 · 偏好哪种 tile 形状取决于什么？

<details>
<summary>参考思路与答案</summary>

### Hints

观察哪个轴在内存里连续。

### Reference Answer

tile 形状会改变连续访问比例、每 program 工作量和尾部。硬件映射还由编译器选择。

### Further Discussion

需要同时考虑其他输入和输出的地址模式。

### Experiment Design

固定元素总数，比较 8×32 与 32×8 的代码和计数器。

### Related Technologies

coalescing、layout inference

</details>
