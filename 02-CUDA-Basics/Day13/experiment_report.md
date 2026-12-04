# Day 13 · Stream 流水线实验

## 实验问题与假设

在数据量、分块和 kernel 相同时，Pinned Memory 和双 stream 让拷贝与计算获得更多实际重叠机会。若 kernel 太短、硬件支持有限或每块提交开销太高，端到端时间未必变短。

## 环境

| 项目 | 值 |
|---|---|
| GPU、驱动、CUDA Toolkit、OS | Pending |
| `asyncEngineCount` | Pending |
| 命令和完整 Git SHA | Pending |
| 验证状态 | GPU validation pending |

## 方法

1. 从 [课程命令](README.md#5-project-practice) 运行 CPU 对拍和 CUDA `--check`。
2. 默认规模 N=1,048,579、chunk_size=131,072，主机输入与输出各分配 N 个 FP32。每种模式预热 3 次，测量 7 次并保存中位数、最小和最大值。
3. 计时从开始提交前到最后输出就绪。分配内存、创建 stream、初始化以及正确性扫描均在窗口外。所有模式用同一个 kernel，每轮逐元素验证。
4. 观察设备活动。若已安装 Nsight Systems，可以另跑一次以下命令。先用默认规模看稳态区间，再为尾块单独使用 `--check`。

```bash
nsys profile --trace=cuda -o build/day13/stream-trace ./build/day13/stream_pipeline
```

打开捕获文件，定位各模式的 stream、设备 kernel 和 CUDA memcpy 行，用实际时间区间交叠判断重叠。Profiler 运行单独保存，性能统计来自普通运行。缺少 profiler 时保留“重叠 Pending”。

## 数据与解释

[CSV 模板](results/benchmark-template.csv) 的时间列需由真实运行填入。同步变异与异步变异还会改变 stream 数与设备缓冲区数，不能从单组差值独立归因于 API 异步。优先比较两个同步条件的内存差异、或两种双流异步条件的内存差异。追加单流异步组能继续控制 stream 数。计时不能替代设备活动时间线。

## 结论

CPU 模型验证分块、尾部、缓冲区归属、范围覆盖和算术输出。真实 GPU PASS 日志、墙钟时间及重叠证据均为 Pending。
