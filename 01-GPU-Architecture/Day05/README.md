# Day 5 · Warp 分歧（Warp Divergence）

用同一个 CUDA kernel、同一批任务和同一组逻辑结果，对比 warp 内路径一致与交错的两种排列。学习状态见 [课程进度](../../PROGRESS.md)。CUDA 实机验证与计时为 **GPU validation pending**。

## 1. Knowledge Framework

- 能从块内线程索引和条件计算 Warp/Lane，识别 warp 内分歧，并区分末尾 lane 无效与活跃线程走不同路径。
- 能构造两种等价的输入任务排列，按原索引恢复结果，再设计可解释的对照实验。
- 能区分源码的 `if`、PTX 的分支或谓词，以及目标 GPU 的 SASS。能用实际指令支持性能解释。

前置是 [Day 2 的 Warp 与线程索引](../Day02/README.md)、[Day 3 的全局访存](../Day03/README.md) 和 [Day 4 的块内 barrier](../Day04/README.md)。若未完成这些课，先手算一个 128 线程的块处理 65 个元素时，有几个 warp 含有效 lane，最后一个含有效 lane 的 warp 有多少有效线程，再复查块级同步的参与条件。

### 学习时间安排

| 环节 | 时间 | 学习产出 |
|---|---:|---|
| 前置复查 | 30 分钟 | 写出 warp 号、lane 号和边界索引 |
| 原理与手算 | 70 分钟 | 画出两种排列的路径掩码 |
| C++ 基础补齐 | 30 分钟 | 手算一轮 32 位无符号更新 |
| 阅读上游代码 | 45 分钟 | 标注奇偶子组的参与者与同步范围 |
| 实践 | 90 分钟 | CPU 模型与测试，可用时运行 GPU 正确性 |
| 实验设计与计时 | 60 分钟 | 说明变量与一致性校验，准备测量表 |
| 研究拓展 | 30 分钟 | 写出重排开销与可能收益来源 |
| 验收 | 45 分钟 | 自测并完成一题实验设计 |

必做共 **400 分钟（6 小时 40 分钟）**。选做 40 分钟，比较短分支的 PTX 与 SASS 或运行 profiler。

## 2. Fundamentals

### Warp 内读条件与掩码

CUDA 给每个线程维护自己的逻辑状态。GPU 按 warp 调度指令，同一指令只对当前参加的 lane 生效。若同一 warp 的活跃线程在同一个动态分支点选择不同路径，就出现 **branch divergence**。不同路径的指令各自使用相应的活跃 lane，之后才能在共同代码处继续。当条件在每个 warp 内一致、但不同 warp 的结果不同，这些 warp 内部都没有这次分歧。

```text
同一组 64 个逻辑任务，32 个 L、32 个 R

grouped       warp 0 [LLLL ... LLLL]   warp 1 [RRRR ... RRRR]
interleaved   warp 0 [LRLR ... LRLR]   warp 1 [LRLR ... LRLR]

交错 warp 的位掩码（bit 0 对应 lane 0）
L = 0x55555555        R = 0xAAAAAAAA
```

以 32 lane 的 warp 为例，只考虑不同路径的指令体。设左右路径分别有 Cₗ 和 Cᵣ 个单位成本，参与线程数分别为 nₗ 和 nᵣ。假设每条非空路径单独计费，路径体的有用 lane-slot 比例为：

```text
(n_L * C_L + n_R * C_R) / (32 * (present_L * C_L + present_R * C_R))
```

两条路径成本相同、各有 16 lane 时为 50%；完整 warp 全部走同一路时为 100%。只有 1 个有效 lane 的尾部 warp，即使没有内部路径分歧，比例也只有 1/32。这个模型忽略重汇合、调度和内存延迟，用于推导掩码影响。路径长度不等时，不能用简单的 50% 概括耗时。

### 谓词化与同步

编译器可能将短 `if` 转成谓词指令（predicated instruction），或者用 `selp` 选择值。谓词为假的线程不产生该指令的结果，但 warp 仍可能调度这条指令。源码语句中的 `if` 个数不能确定目标机器分支数。PTX 是虚拟指令集，最终查看目标架构 SASS，并区分用于边界、循环与数据选择的控制流。

Volta 及以后的 Independent Thread Scheduling 允许更细粒度的线程调度。跨线程传递数据仍要用语义匹配的同步方式。对块级 barrier 的条件一致性要求见 [Day 4](../Day04/README.md)。研究某个 warp 的掩码时，需要先根据计算语义确定哪些线程应参与，再选择 warp 级原语和参与 mask。

## 3. Prerequisites

- [Warp 与 Lane](../../knowledge-base/gpu/warp.md) 和 [分歧与谓词化速查](../../knowledge-base/gpu/warp-divergence.md) 给出同一分支点的参与范围。
- Python 整数不会自然截断到 32 位。CPU 模型每轮用 `& 0xffffffff` 复现 C++ `std::uint32_t` 的无符号模 2³² 运算。本课把数值和路径标签保存在同一个任务记录里。
- 复看 [全局内存合并访问](../../knowledge-base/gpu/global-memory-coalescing.md)。两种排列都从连续物理位置提交同样数量的读写，逻辑索引由主机恢复。

## 4. Source Code Analysis

阅读 NVIDIA CUDA Samples 的固定版本 [binaryPartitionCG.cu](https://github.com/NVIDIA/cuda-samples/blob/aeab82ff306b12ae980f40109d9b0152f77b1f12/cpp/3_CUDA_Features/binaryPartitionCG/binaryPartitionCG.cu)。代码把线程块分成 32 线程的 tile，在 tile 中按输入奇偶性调用 `binary_partition`，并让对应子组分别做 `reduce`。子组使参与某次集合计算的线程明确，仍属于原来的父 tile。它不会把不同 warp 中的同类型任务移到一起。注意样例中用子组 rank 0 写入汇总以及用 `cg::sync(tile32)` 同步父 tile 的位置。

[本课 benchmark](examples/warp_divergence.cu) 采用另一种办法。主机先按逻辑索引准备 `(value, right)`，再决定连续的物理数组中如何摆放任务。每个完整的 64 任务组，分组版维持原顺序；交错版读取的逻辑索引依次是 0、32、1、33 … 31、63，相对后续组的基址移动。剩余不完整的一组保留原序。kernel 本身只按物理索引访问任务，通过真实标签进入不同的等轮数无符号运算函数。正确性检查把每个物理输出和对应逻辑索引的 CPU 参考值比较。

## 5. Project Practice

从仓库根运行 [CPU 模型](examples/divergence_model.py) 与 [测试](tests/test_divergence_model.py)。使用 Python 3.10+ 和标准库。先比较 N=64、65、33，观察为什么只对完整的 64 任务组重排。

```bash
python -B 01-GPU-Architecture/Day05/examples/divergence_model.py --size 65
python -B -m unittest discover -s 01-GPU-Architecture/Day05/tests -v
```

使用 [Colab Notebook](experiments/day05_colab.ipynb)，或在装有 NVIDIA GPU 与 nvcc 的运行时编译。第一条运行命令校验 65 个任务和尾部，第二条保存正式计时数据。

```bash
mkdir -p build/day05
nvcc -O3 -lineinfo -arch=native -std=c++17 01-GPU-Architecture/Day05/examples/warp_divergence.cu -o build/day05/warp_divergence
./build/day05/warp_divergence 65 both 3 --check
./build/day05/warp_divergence 1048576 both 32 > build/day05/day05-gpu.csv
```

进阶用 [短分支探针](examples/short_branch.cu) 做编译对照。用 `nvcc -O3 -std=c++17 -ptx 01-GPU-Architecture/Day05/examples/short_branch.cu -o build/day05/short_branch.ptx` 查看 PTX。再用 `nvcc -O3 -arch=native -std=c++17 -cubin 01-GPU-Architecture/Day05/examples/short_branch.cu -o build/day05/short_branch.cubin` 生成 GPU 机器码，并用 `cuobjdump -sass build/day05/short_branch.cubin` 反汇编。对照输入 flag 对应的谓词或选择指令，分别标记索引边界的判断和真正的数据分支。编译器可能生成不同形式，记录实际输出和目标架构。

## 6. Experimental Research

[实验报告](experiment_report.md) 固定同一个 benchmark kernel、输入记录总量、每条路径任务数、循环次数、block size 和连续物理访存。本课每个完整组的执行成本若因分歧增加，可能表现为更多动态 warp 路径操作或更少有用 lane。用实际 PTX/SASS 与可用的 profiler 源码计数核对解释。

测试建议先固定 N=2²⁰，分别用 4、32 和 128 次迭代对照排列，再看同一配置重复运行的波动。模型比例不能直接换成延迟倍数。保持主机重排成本与设备 kernel 计时分开，之后才判断端到端是否划算。

## 7. Research Extension

将“编排工作以减少同 warp 的异质任务”与实际图遍历、稀疏计算或可变长序列处理联系起来。比较预先分桶、按需调度和保持原顺序时的重排开销与负载均衡。Day 6 的归约会再次遇到活跃 lane 随步骤减少的现象，可用本课区分分支分歧、尾部闲置和同步等待。

## 8. Assessment

验收条件为独立回答前六题至少五题、运行 CPU 测试，并能说明为什么两种排列在逻辑顺序上的输出一致。完成一道研究题的实验设计；有 GPU 时再附真实环境、正确性和采样结果。

1. 为什么 warp 0 全真、warp 1 全假可以没有 warp 内分歧？
2. 交错布局中，lane 5 选哪个分支，右路径的最低 8 个 mask bit 是什么？
3. 完整 warp 中每条路径各 16 个 lane 且成本相同，理论路径 lane-slot 比例是多少？
4. N=65 的第三个 warp 只有一个有效 lane。它是混合 warp 吗？
5. 交错布局中，前 6 个物理槽对应哪些逻辑索引？
6. 为什么重排时必须同时移动值与标签？
7. 哪两种指令形式可能替代短源码分支？如何确认？
8. 为什么要分别查看边界、循环与标签判断的分支？
9. 为什么同一个 kernel 用两种输入比编译两个不同 kernel 更适合本实验？
10. 即使分组的 kernel 更快，什么时候端到端性能可能更差？

<details>
<summary>参考答案</summary>

1. Warp 分歧发生于同一个 warp 中。每个 warp 内的条件结果一致。
2. 右路径，最低 8 bit 为 0xAA。
3. 50%。两条路径都发出，且每次一半 lane 有效。
4. 不是混合 warp。它的有效 lane 少，原因是尾部边界。
5. 0、32、1、33、2、34。
6. 标签决定该任务的运算。只移动值会把值与错误的路径匹配。
7. 谓词控制的算术与选择指令。可查看 PTX 和对应目标 GPU 的 SASS。
8. 它们来自不同动态控制点。把它们混在一起可能错把边界或循环行为归因于数据排列。
9. 相同机器码和访存布局控制了更多变量，区别来自输入标签在 warp 内的分布。
10. 任务打包、重排与输出恢复开销可能大于 kernel 节省，或重排损害其他阶段的局部性。

</details>

继续完成 [开放性研究问题](research_questions.md)，查阅 [官方参考资料](references.md)。
