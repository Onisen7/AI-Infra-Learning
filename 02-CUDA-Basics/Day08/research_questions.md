# Day 8 · 开放性研究问题

先写出预测与实验条件，完成后再展开答案。

## Research Question 1 · 从题面到 solve 合同，哪些条件必须固定？

<details>
<summary>参考思路与答案</summary>

### Hints

列出缓冲所有权、类型、长度和写回位置。

### Reference Answer

输入输出是设备指针，调用者负责生命周期。保留平台入口与参数，写满 C 的合法范围。

### Further Discussion

比较平台和本地测试器中谁负责同步。

### Experiment Design

粘贴前核对 starter，先 Test 正负整数与尾块，再记录 Submit 的真实结果。

### Related Technologies

ABI、CUDA Runtime

</details>

## Research Question 2 · 为什么不要对 N=0 启动零个 block？

<details>
<summary>参考思路与答案</summary>

### Hints

检查网格维度的合法范围。

### Reference Answer

没有元素时适配器直接返回是本地定义的 no-op，避免把不合法 launch 留给 runtime。

### Further Discussion

平台可能给正数约束，本地接口可额外定义空输入。

### Experiment Design

本地将 output[N] 设置为哨兵，验证零长度不改变该值。

### Related Technologies

Grid geometry、边界合同

</details>

## Research Question 3 · N 很小时，GPU event 的时间能解释全部延迟吗？

<details>
<summary>参考思路与答案</summary>

### Hints

把 API 发起、排队、设备执行、等待分别画出。

### Reference Answer

GPU event 反映所记录 stream 的时间区间，主机同步计时还包含 CPU/driver 和调度成本。

### Further Discussion

区分首次初始化、热启动与多次 host 调用。

### Experiment Design

固定内存已驻留，扫四个 N，分别保存事件中位数和主机同步中位数。

### Related Technologies

Launch latency、CUDA Events

</details>

## Research Question 4 · 加法精度为什么用四分之一和八分之一作测试数据？

<details>
<summary>参考思路与答案</summary>

### Hints

考虑二进制中能否有限表示。

### Reference Answer

这些小数及本用例的和在 FP32 可准确表示，适合严格逐项对拍。一般输入应写明 NaN、Inf 与容差策略。

### Further Discussion

对大幅度消去、上溢和次正规值分别规定参考规范。

### Experiment Design

扩展 CPU 参考数据前先确定舍入规则和期望。真实平台的数值容差以题面为准。

### Related Technologies

IEEE 754、Test fixtures

</details>

## Research Question 5 · Block size 改大如何同时影响小 N 和大 N？

<details>
<summary>参考思路与答案</summary>

### Hints

计算网格数和末块无效线程。

### Reference Answer

小 N 很多线程可能闲置，大 N 改块大小会改变每 SM 驻留与并行分布。带宽主导时差异可能不大。

### Further Discussion

避免只从一次运行选择最快参数。

### Experiment Design

固定输入和设备，扫 64、128、256，各先对拍再测两列时延。

### Related Technologies

Occupancy、尾部利用率

</details>
