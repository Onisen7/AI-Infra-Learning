
# Day 1 · GPU 与 CUDA 初识

学习状态为 **Completed**，由学习者确认。例程和实验按课程摘要自主整理。原始实验结果待补充。

## 1. Knowledge Framework

从 Vector Add（向量加法）回答三个问题：哪些工作可以并行，GPU 时间花在哪里，怎样通过实验证明瓶颈。目标是能写出 CPU 和 CUDA 版本，并读懂算术强度和 Roofline。

## 2. Fundamentals

### CPU、GPU 和并行

| 英文术语 | 机制与例子 |
|---|---|
| CPU Core | 典型通用 CPU 核心有较复杂的取指、控制、缓存和执行资源，擅长降低单条依赖链或复杂控制流的延迟。CPU 也能用多核和 SIMD 提高吞吐。 |
| GPU | 典型 NVIDIA GPU 通过多个 SM 同时推进大量线程，适合并行、规则的工作。GPU 中的 CUDA Core 通常指具体类型的执行通道，和完整 CPU core 的组织层级不同。 |
| Latency / Throughput | 延迟是单项开始至完成的时间，吞吐是单位时间完成的工作。例如响应请求要 20 ms，同时完成 10 个请求可达约 500 请求/秒。 |
| Serial / Parallel Computing | 串行版本的循环依次处理元素，并行版本让多个执行单元一起工作。递推 `x[i] = x[i-1] + 1` 有直接依赖，`c[i] = a[i] + b[i]` 的各个输出彼此独立。 |
| Data Parallelism | 对多个元素应用同一种操作。对一百万个独立元素做加法，可以给每个 CUDA 线程一个索引。 |

CPU Pipeline（流水线）让多条指令的取指、译码、执行等阶段重叠。Branch Prediction（分支预测）猜测下一条路径以维持流水，猜错时处理器需要恢复正确路径。Out-of-Order Execution（乱序执行）允许独立指令在等待数据的指令前执行，提交仍保持程序所需的可见顺序。例子是一次读取遇到 cache miss 时，后面独立的整数加法可能先执行。

SIMD（Single Instruction, Multiple Data）通过向量指令处理多个 lane，例如在一条指令里加八对 FP32 数值。SIMT（Single Instruction, Multiple Threads）对程序暴露各自拥有索引和逻辑状态的线程，硬件按 warp 发射集合指令。NVIDIA CUDA 的一个 warp 含 32 个线程。若同一 warp 的部分线程走 `if`、其余走 `else`，两条路径可能以不同 active mask 执行，空闲 lane 会降低效率。这是 Warp Divergence（warp 分歧）。一个 warp 因依赖或访存停顿时，调度器可发射另一个就绪 warp 来隐藏延迟，即 Latency Hiding。

### 从主机到 GPU

Register（寄存器）保存线程的操作数或中间值。ALU（算术逻辑单元）执行算术和逻辑指令。Memory（内存）保存更大规模的输入输出，通过寄存器和缓存层级为执行单元供数。CUDA 新手可把 Host 看作发出命令的 CPU 一侧，把 Device 看作执行并行任务的 GPU 一侧。CUDA Kernel 是可在设备上被许多线程执行的函数。

```mermaid
flowchart LR
    A["Host 输入"] -->|"cudaMemcpy H2D"| B["cudaMalloc 分配的设备缓冲区"]
    B --> C["GPU Kernel: 每个线程加一对元素"]
    C -->|"cudaMemcpy D2H"| D["Host 验证结果"]
    C --> E["cudaFree 释放设备缓冲区"]
    D --> E
```

CUDA kernel 的发起和调度有固定成本，即 Kernel Launch Overhead。GPU 可能还要支付传输和同步时间。对很短的向量，固定成本可能主导总时间。设备侧时间和主机观察到的时间对应不同的边界。

### 性能模型

- FLOP 是浮点操作次数。FLOPS 表示每秒浮点操作数。一次 FMA 按常用统计口径计乘和加两次 FLOP。
- Arithmetic Intensity（算术强度）等于 FLOP 除以选定内存层的传输字节数。FP32 Vector Add 逻辑上每元素读 8 B、写 4 B，执行 1 FLOP，强度约为 0.083 FLOP/B。
- Roofline Model 的基本上界为 `min(峰值算力, 带宽 × 算术强度)`。上界由带宽侧限制时称 Memory Bound，由算力侧限制时称 Compute Bound。实际结果也可能受启动、并行度或其他资源限制。12 B 是逻辑字节数，DRAM 实际流量要考虑缓存、事务和访问模式。
- Operator Fusion（算子融合）让 `relu(a + b)` 在一个 kernel 中执行，可减少一次启动及中间张量的写回和再读取。实现与调度合适时才会转化为耗时收益。

## 3. Prerequisites

先读 [数组](../../knowledge-base/cpp/arrays.md)、[指针](../../knowledge-base/cpp/pointers.md)、[寄存器与 ALU](../../knowledge-base/computer-architecture/register-alu-memory.md)、[指令执行](../../knowledge-base/computer-architecture/instruction-execution.md) 和 [Cache](../../knowledge-base/computer-architecture/cache.md)。区分 [SIMD 与 SIMT](../../knowledge-base/gpu/simd-simt.md) 以及 [算术强度](../../knowledge-base/gpu/arithmetic-intensity.md)。

## 4. Source Code Analysis

- [CPU C++](examples/cpu_vector_add.cpp) 用 `std::vector` 保存三个连续数组，一个循环依次计算每个结果。验收值写在程序中。编译器可能自动向量化，课程中的串行指源代码只有一个循环线程。
- [Python/NumPy](examples/cpu_numpy_compare.py) 用列表循环和 `np.add(..., out=...)` 比较。数据值相同，表示方式、解释器开销和机器指令可能不同。列表分配与表示转换在计时之外。
- [CUDA C++](examples/vector_add.cu) 用 `cudaMalloc` 申请设备缓冲区，用 `cudaMemcpy` 传输入及取回输出。kernel 根据 block、thread 坐标计算全局索引，并检查 `index < count`。启动后检查 `cudaGetLastError`，同步后检查设备执行错误，再释放并验证。

## 5. Project Practice

从本目录运行。CPU 示例需要 C++17 编译器。Python 需要 NumPy。CUDA 示例需要 NVCC 和 NVIDIA GPU。

```bash
c++ -std=c++17 -O2 examples/cpu_vector_add.cpp -o cpu_vector_add
./cpu_vector_add
python -m pip install numpy
python examples/cpu_numpy_compare.py
nvcc -std=c++17 -O2 examples/vector_add.cu -o vector_add
./vector_add
```

阅读 [GPU-Puzzles](https://github.com/srush/GPU-Puzzles) 的 Map 和 Zip 项目入口。先把串行加法循环改成加常量，再想 CUDA 里如何为每个索引分配线程，最后对照 Day 2 教学实现。

## 6. Experimental Research

运行 [PyTorch benchmark](experiments/cpu_gpu_benchmark.py) 或 [Colab notebook](experiments/cpu_gpu_benchmark.ipynb)，使用 100、1 000、10 000、100 000、1 000 000、10 000 000 个 FP32 元素比较 CPU、GPU 驻留和 GPU 端到端计时。CPU 环境可执行 `python experiments/cpu_gpu_benchmark.py --cpu-only`。GPU 环境通过官方方式安装 CUDA 版 PyTorch，并使用 `--require-cuda` 明确选择 GPU 实验。记录方式和局限见 [实验报告](experiment_report.md)。

## 7. Research Extension

对比向量加法和 tiled 矩阵乘法的强度。进一步用 [Roofline](../../knowledge-base/gpu/roofline-model.md) 分析算子融合前后中间张量的流量变化，并把模型预测与真实时间对照。

## 8. Assessment

能从头解释向量加法的数据流，手算逻辑访存量，区分 FLOP 和 FLOPS，以及说明三种计时对于不同场景的意义。完成 [五道研究问题](research_questions.md)，需要核对概念时查阅 [参考资料](references.md)。下一课为 [Day 2](../Day02/README.md)。
