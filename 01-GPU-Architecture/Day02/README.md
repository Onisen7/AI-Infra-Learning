
# Day 2 · CUDA Programming Model and GPU Thread Scheduling

学习状态为 **In Progress**。课程和实验代码已归档，学习者尚未确认全部完成。CUDA C++ 和 Numba 实机验证为 **GPU validation pending**。

## 1. Knowledge Framework

从一维索引走到硬件线程调度。目标是解释 Thread、Block、Grid 如何组织，手算 warp/lane，理解块驻留受什么限制，并用测量比较 Block Size。

## 2. Fundamentals

### 逻辑线程和物理资源

Thread（线程）有自己的逻辑索引和状态。Block（线程块）是一组可以按块内规则共享数据和同步的线程。Grid（网格）是一次 kernel 启动的所有块。SPMD（Single Program, Multiple Data）描述各线程运行同一个程序并用索引处理不同数据，线程可以走不同控制路径。SIMT 描述 NVIDIA GPU 如何按 warp 组织指令发射。

一个普通 CUDA Block 在单个 SM（Streaming Multiprocessor）上执行，一个 SM 可以同时驻留多个块。调度器在有足够资源时安排后续块，逻辑线程总数可以大于物理执行资源数量。默认无法预测普通 block 的启动或完成顺序，程序不能依赖 block 编号安排跨块依赖。常规跨块阶段可用同一 stream 中后续 kernel 作为边界。

```mermaid
flowchart LR
    G["Grid: 本次启动的所有块"] --> B["Block: 驻留在一个 SM"]
    G --> C["其他 Block: 可与 B 同时驻留或稍后运行"]
    B --> W["Warp: 32 个线程"]
    W --> L["Lane: warp 内位置 0–31"]
    W --> S["Warp Scheduler: 发射就绪指令"]
```

| 资源 | 作用 |
|---|---|
| CUDA Core | 某类标量算术执行通道。具体支持和吞吐随架构变化。 |
| Tensor Core | 适合特定数据类型与形状的矩阵乘累加。普通逐元素加法不会因此获得加速。 |
| Warp Scheduler | 从其管辖的就绪 warp 中选择可发射的指令。更多驻留 warp 可增加候选，依赖、访存、执行管线仍可能限制发射。 |
| Register File | 物理寄存器文件为线程保存寄存器值。每线程用量与分配粒度会影响单 SM 可驻留的块数。 |
| Shared Memory | 同一块的线程可显式使用的片上存储。块内通信还需要合适的同步和可见性规则。 |

### 索引、边界与循环

一维索引为 `i = blockIdx.x * blockDim.x + threadIdx.x`。对正整数块大小 `B` 和非负 `N`，`N / B + (N % B != 0)` 可求向上取整，或在确认不溢出时用 `(N+B-1)/B`。例如 N=65、B=32 需要 3 块，只有 index=64 在尾块有效。每次加载或写回前要守住 `i < N`。

`warp_in_block = threadIdx.x / 32`，`lane = threadIdx.x % 32`。逻辑网格 warp ID 可定义为 `blockIdx.x * ceil(B/32) + warp_in_block`。B=33 时每块占两个 warp，第二块第一个线程对应 ID 2、lane 0。逻辑 ID 只用于推导索引，硬件调度身份随实际执行决定。

在 Grid-stride Loop 中，线程从全局索引开始，每次加 `gridDim.x * blockDim.x`。例如 2 块、每块 32 线程时，线程 1 访问 1、65、129，直到超过范围。每轮相邻线程仍访问相邻元素，网格规模和数据规模可以独立选择。

### Occupancy 与带宽

Theoretical Occupancy 是资源限制下可驻留 warp 数除以该设备每 SM 的最大 warp 数，每个块的 warp 数向上取整。Achieved Occupancy 是运行时 profiler 观察到的平均活跃 warp 比例，受调度、尾部工作和输入大小影响。GPU 利用率还取决于指令发射、内存和执行管线，理论 100% 只说明驻留资源够用。

Register Pressure（寄存器压力）来自同一时刻需要保留的值。增加每线程寄存器用量可能减少驻留 warp，也可能避免溢出或增加复用。Latency Hiding 指存在足够就绪工作时，调度器可以让其他 warp 推进。可驻留的 warp 数量、内存带宽、依赖和执行资源均有限。

Effective Memory Bandwidth（有效带宽）为逻辑读取和写入字节之和除以耗时。FP32 Vector Add 是 12N 字节。CUDA Events 在同一 stream 中标记开始和结束，经同步后求间隔，可排除外部 H2D/D2H。小 kernel 批量发起可以减小计时粒度影响，重复访问可能命中缓存。有效逻辑带宽与 profiler 观测的 DRAM 带宽采用不同统计边界。

## 3. Prerequisites

复习 [整数除法](../../knowledge-base/cpp/integer-division.md)、[位运算](../../knowledge-base/cpp/bitwise-operations.md)、[SIMT](../../knowledge-base/gpu/simd-simt.md)、[Warp](../../knowledge-base/gpu/warp.md)、[SM](../../knowledge-base/gpu/sm.md) 和 [Occupancy](../../knowledge-base/gpu/occupancy.md)。

## 4. Source Code Analysis

- [Thread Index Explorer](examples/thread_index.cu) 用结构体按全局索引保存 block、thread、global、逻辑 warp 和 lane。主机有序打印并校验行，便于观察 33 线程块的部分 warp。
- [Device Info](examples/device_info.cu) 用 `cudaGetDeviceCount` 与 `cudaGetDeviceProperties` 读取真实设备限制，用运行时 API 记录 driver/runtime 版本。
- [Vector Add](examples/vector_add.cu) 让线程检查尾块并加整数。两个输入各读一次，每个合法线程只写自己的输出。
- [Grid-stride Loop](examples/grid_stride_loop.cu) 用 64 个线程覆盖 1003 个元素。循环步长等于 grid 启动的逻辑线程总数，主机验证每个输出。

## 5. Project Practice

完成 [Map、Zip、ReLU、乘法与尾部测试](gpu_puzzles/README.md)。先用模拟器确认逻辑，再在 GPU 环境运行 C++ 示例。以下命令从本目录执行。

```bash
mkdir -p bin
for example in thread_index device_info vector_add grid_stride_loop; do
  nvcc -O3 -std=c++17 "examples/$example.cu" -o "bin/$example" || exit 1
  "bin/$example" || exit 1
done
```

## 6. Experimental Research

[Block Size Benchmark](experiments/block_benchmark.cu) 默认对 2²² 个 FP32 元素测试 16、32、64、128、256、512、1024 线程块。程序先核对设备、kernel 与 grid 限制，再预热、计时、验证输出并打印理论 occupancy 与带宽。命令、进阶尺寸、采样边界和结果表见 [实验报告](experiment_report.md)。也可使用 [Day 2 Colab Notebook](experiments/day02_colab.ipynb)。

## 7. Research Extension

Compute 描述要计算的值，例如 `c[i] = a[i] + b[i]`。Schedule 决定如何实现它，例如 block 大小、分块、向量化和内存布局。Auto-tuning 在合法候选中验证正确性、测量并按给定硬件和输入选择较优配置。这里只比较 block 大小。后续编译器还可以搜索 tile size、线程映射和不同数据布局。

## 8. Assessment

手算 N=65、B=33/32 时末块有效索引与逻辑 warp ID，用 simulator 或硬件输出检查。说明理论 occupancy 的计算、为何不能假定块顺序，以及如何用两项真实 profiler 指标定位慢的 kernel。练习见 [七道研究问题](research_questions.md)，延伸阅读见 [参考资料](references.md)。
