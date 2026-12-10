# Day 39 · 研究题

先写下猜想，再展开参考思路。

## Research Question 1 · 为什么保留多个 IR 阶段？

<details>
<summary>提示与参考思路</summary>

### Hints

定位不同结构首次出现的位置。

### Reference Answer

中间阶段分别处理算子语义、缓冲区与控制流，便于诊断。

### Further Discussion

逐步降层可在仍有高层结构时优化。

### Experiment Design

保存输出并圈出首次出现 memref 和 scf 的阶段。

### Related Technologies

Multi-level IR

</details>

## Research Question 2 · 看见 memref 后还需要关注什么？

<details>
<summary>提示与参考思路</summary>

### Hints

寻找写入目标及其可能共享的底层缓冲。

### Reference Answer

描述符能表示布局和别名。读写与返回必须符合调用契约。

### Further Discussion

复用缓冲区有时需要证明原值不再使用。

### Experiment Design

检查返回 arg0，并另画允许输入只读时的版本。

### Related Technologies

Alias、Bufferization

</details>

## Research Question 3 · 如何从循环读出 broadcast 的索引？

<details>
<summary>提示与参考思路</summary>

### Hints

对比外层和内层索引变量。

### Reference Answer

读取偏置用内层列下标，写出使用行列。相同行外的读取地址可重复。

### Further Discussion

融合可以让读取直接进入算术。

### Experiment Design

换成 3×5 查出 bias 访问的范围。

### Related Technologies

Indexing maps

</details>

## Research Question 4 · 为什么当前流程有两组循环？

<details>
<summary>提示与参考思路</summary>

### Hints

数一数中间张量的生产者与消费者。

### Reference Answer

广播生成中间值，加法再逐项使用。直接降层保留两阶段。

### Further Discussion

融合需要另外的变换与正确性验收。

### Experiment Design

比较两阶段和手写一阶段的访存。

### Related Technologies

Loop fusion

</details>

## Research Question 5 · 转换中的错误最好在何时发现？

<details>
<summary>提示与参考思路</summary>

### Hints

准备一个无效的输入模块。

### Reference Answer

尽早验证输入；每阶段的输出继续验证并记录失败阶段。

### Further Discussion

合法 IR 仍需执行对拍。

### Experiment Design

只改 broadcast 轴并记录实际工具诊断。

### Related Technologies

Verifier、Pass pipeline

</details>
