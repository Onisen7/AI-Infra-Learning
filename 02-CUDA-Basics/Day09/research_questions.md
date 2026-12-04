# Day 9 · 开放性研究问题

先写出预测与实验条件，完成后再展开答案。

## Research Question 1 · 为什么 launch 后出现成功却仍可能在同步处失败？

<details>
<summary>参考思路与答案</summary>

### Hints

区分交给设备队列与设备完成。

### Reference Answer

启动校验通过只说明没有观察到提交错误。执行时的问题可能由同步或后来 API 报告。

### Further Discussion

把多个 launch 放在 stream 后再同步，分析归因难度。

### Experiment Design

用 CPU 模型比较 launch-fail 与 execution-fail 的阶段序列。GPU 实验单独保留真实的零线程错误记录。

### Related Technologies

Asynchronous execution、Runtime API

</details>

## Research Question 2 · PeekAtLastError 与 GetLastError 为什么要分开理解？

<details>
<summary>参考思路与答案</summary>

### Hints

思考第二次查询会不会看到同一个状态。

### Reference Answer

Get 取值并重置 last-error，Peek 保留它。先记录错误名与调用点，避免后续成功日志掩盖失败。

### Further Discussion

区分 last-error 与某个 CUDA API 的返回状态。

### Experiment Design

运行独立进程的 --invalid-launch，核对读取后的 Peek 状态。

### Related Technologies

Last-error state、Diagnostics

</details>

## Research Question 3 · 为什么不用故意越界来演示所有错误？

<details>
<summary>参考思路与答案</summary>

### Hints

比较配置错误、执行错误和失效 CUDA 上下文。

### Reference Answer

零线程 launch 就能稳定教学提交边界。严重执行错误可能继续影响已使用的上下文，定位真实越界宜用独立进程与工具。

### Further Discussion

给后续调试设置最小可复现用例与独立日志。

### Experiment Design

对正常的 guarded kernel 运行 compute-sanitizer，保留实际工具证据。

### Related Technologies

Compute Sanitizer、错误隔离

</details>

## Research Question 4 · 数据结果错，CUDA 错误码可能仍是成功吗？

<details>
<summary>参考思路与答案</summary>

### Hints

想象线程把合法内存中的位置写错。

### Reference Answer

合法地址和有效 launch 仍可能产生逻辑错误。必须读回缓冲，使用独立 CPU oracle 按位或按容差对照。

### Further Discussion

加入哨兵输出检测漏写。

### Experiment Design

本地模型把加数改变 1，核对为何阶段顺序一致但参考数据不匹配。

### Related Technologies

Correctness oracle、Boundary testing

</details>

## Research Question 5 · 为什么调试同步不宜直接沿用为性能版本？

<details>
<summary>参考思路与答案</summary>

### Hints

设备同步等待的范围是什么？

### Reference Answer

全设备同步使阶段易定位，也会等待其他工作。性能版本应保留真实依赖，优先用目标 stream 或 event 限定范围。

### Further Discussion

分析多 stream 的独立工作能否同时推进。

### Experiment Design

先复现单流正确性，再测不同同步范围的时间线；保留同样的输出和工作量。

### Related Technologies

Streams、CUDA Events

</details>
