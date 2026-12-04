
# Day 3 · 全局内存与合并访问

课程资料已生成。学习者完成状态见 [课程进度](../../PROGRESS.md)。CUDA 编译、运行与性能测量为 **GPU validation pending**。

## 1. Knowledge Framework

从一个问题出发：相同数量的 FP32 元素，每个线程各读一个、写一个，为什么更换线程到地址的映射就可能改变耗时？

- 能画出 thread → byte address → 32 B sector 的映射，并解释 `stride` 和对齐的影响。
- 能用同一个 CUDA kernel 比较连续和跨步读取，区分单 warp 的请求、cache 命中与 DRAM 流量。
- 能验证结果并说明有效逻辑带宽的分子、计时边界和实验局限。

前置是 [Day 2 的一维索引、Warp/Lane 与边界判断](../Day02/README.md)。Day 2 仍在学习中。开始前用 10 分钟手算 N=65、B=32 的末块有效线程；若不熟悉 Warp/Lane，再运行 Day 2 的 Thread Index Explorer 或看示例源码。

### 学习时间安排

| 环节 | 时间 | 交付 |
|---|---:|---|
| 预习和检查 Day 2 前置 | 30 分钟 | 手算一维索引和末块 |
| 原理与手算 | 70 分钟 | 画三种扇区映射 |
| 基础补齐 | 35 分钟 | 写出 row-major 的地址表达式 |
| 上游源码 | 45 分钟 | 标出转置的读写方向 |
| 实践 | 90 分钟 | CPU 测试与 CUDA 实机正确性，或完成部署准备 |
| 实验设计与结果解释 | 60 分钟 | 写出对照表、假设和限制 |
| 研究拓展 | 30 分钟 | 说明为何转置需要重排 |
| 验收 | 40 分钟 | 完成自测和至少一道实验设计题 |

必做共 **400 分钟（6 小时 40 分钟）**。进阶选做约 40 分钟，用 profiler 比较 stride 1 与 8 或推导同一扇区的跨 warp 重用。

## 2. Fundamentals

### 从指令到内存请求

CUDA global memory 是设备侧可被多个线程访问的地址空间。对同一条全局访存指令，warp 内每个活跃 lane 提供自己的地址。用 NVIDIA 文档中 compute capability 6.0 及以上的标量 FP32 模型，把地址按 32 B 对齐划分为扇区（sector）。一个扇区覆盖 8 个对齐的 FP32 元素。warp 请求触及多少不同扇区，就用多少个扇区服务这条访问。缓存可能满足这些请求，再往下走多少流量要单独分析。

```text
地址（B）      0                32               64               96              128
扇区          |       0       |       1        |       2        |       3       |  4
stride=1     | lane 0..7     | lane 8..15     | lane 16..23    | lane 24..31   |
stride=1 +4B | lane 0..6     | lane 7..14     | lane 15..22    | lane 23..30   | lane 31
stride=2     | lane 0..3     | lane 4..7      | lane 8..11     | lane 12..15   | ... 到扇区 7
```

若基址 `A` 为 32 B 对齐、元素大小 4 B、偏移 `o` 以元素计，活跃 lane `l` 访问 `A + 4 × (o + l × stride)`。把各地址除以 32 向下取整并去重，得到扇区数。完整 warp 的对齐连续访问覆盖 4 个扇区。相同访问整体偏移 1 个 FP32 元素会触及 5 个扇区，有效覆盖率为 128/160 = 80%。对齐的 stride 2 覆盖 8 个扇区，128/256 = 50%。lane 顺序可变，扇区集合不变时模型结果不变。

对齐且 32 lanes 均活跃时，stride 1、2、4、8、16、32 分别触及 4、8、16、32、32、32 个读取扇区。最后三个都已达到每 lane 一个扇区，但扇区之间的距离和后续缓存复用仍可能不同。以上是理论单请求结果。有效逻辑带宽按算法请求的总字节数计，实测 DRAM 读写则使用 profiler 与实际硬件数据。

## 3. Prerequisites

- [一维数组](../../knowledge-base/cpp/arrays.md) 与 [整数除法](../../knowledge-base/cpp/integer-division.md) 用于索引和取模。对 row-major 的 `M × N` 矩阵，紧密存储时元素索引是 `row*N + col`。当存储带 padding 时，用实际 leading dimension 替换 `N`。
- [Warp](../../knowledge-base/gpu/warp.md) 决定活跃地址的分组。改变线程映射时，先检查同一条指令中相邻 lane 如何改变行或列，再检查 [缓存](../../knowledge-base/computer-architecture/cache.md) 和边界条件。
- 查阅 [Coalescing 速查](../../knowledge-base/gpu/global-memory-coalescing.md) 和 [内存带宽](../../knowledge-base/gpu/memory-bandwidth.md)，区分逻辑字节、扇区覆盖字节和实际显存流量。

## 4. Source Code Analysis

先看 [NVIDIA 转置示例源码](https://github.com/NVIDIA-developer-blog/code-samples/blob/master/series/cuda-cpp/transpose/transpose.cu) 的三个 kernel：

| 函数 | 观察 |
|---|---|
| `copy` | `threadIdx.x` 改变输入和输出的连续列。两边随 lane 的偏移都是一个元素。 |
| `transposeNaive` | 输入下标沿列变化，写回交换了行列，`x` 变成输出的行。相邻 lane 的写回地址相差一整行。 |
| `transposeCoalesced` | 先按连续列读取到 shared memory tile，块内同步，再按转置索引从 tile 取值并连续写回全局内存。这个版本还可以研究共享内存 bank conflict。 |

本课的 [CUDA 实现](examples/coalescing.cu) 构造相反方向的探针。写回总是 `output[index]`，只改变读取地址。对每个长度 `32 × stride` 的完整 tile，把输出局部索引 `q` 解释成 `lane=q%32` 与 `column=q/32`，读取 `tile_base + lane*stride + column`。同一 warp 因而读同一列；不同 warp 处理不同列。比如 stride=2 时，前两组输出分别读偶数和奇数下标。每个 tile 中的每个元素刚好读取一次，写入也各一次。末尾不足一个完整 tile 的区域按原序复制，`index < size` 保护末块。主机端通过逐 tile、逐列、逐行遍历验证完整结果。

## 5. Project Practice

从仓库根目录运行 [CPU 模型](examples/memory_model.py) 与 [独立索引测试](tests/test_memory_model.py)。Python 3.10+，只使用标准库。先手算 offset=1，再对照程序输出，并尝试只保留 3 个活跃 lane。

```bash
python -B 01-GPU-Architecture/Day03/examples/memory_model.py
python -B 01-GPU-Architecture/Day03/examples/memory_model.py --stride 1 --offset 1
python -B 01-GPU-Architecture/Day03/examples/memory_model.py --stride 1 --offset 7 --lanes 3
python -B -m unittest discover -s 01-GPU-Architecture/Day03/tests -v
```

选择 [Colab Notebook](experiments/day03_colab.ipynb)，或在拥有 NVIDIA GPU 与 nvcc 的环境运行命令。第一轮用 1025 元素验证尾部，第二轮保存默认规模的原始 CSV。程序检查 GPU 启动限制和每项 CUDA API 调用，校验失败会返回非零状态。

```bash
mkdir -p build/day03
nvcc -O3 -lineinfo -std=c++17 01-GPU-Architecture/Day03/examples/coalescing.cu -o build/day03/coalescing
./build/day03/coalescing 1025
./build/day03/coalescing > build/day03/day03-gpu.csv
```

如果环境只有 CPU，完成地址模型与索引对拍，记录实际运行结果，并把 GPU 路径保留为 Pending。

## 6. Experimental Research

[实验报告](experiment_report.md) 提供假设、验证范围与计时方法。默认 N=2²²、Block Size=128。不同 stride 使用相同缓冲区大小、同一个 kernel 和同样的逻辑读写总量。先验证输出，再计时。实测应比较请求层、缓存层和 DRAM 层之间的差异，不能仅凭扇区倍率预测耗时倍率。

任选进阶设计：固定 stride=8，将 N 从约 2¹⁶ 提高到 2²⁴，比较合并访问比例与有效带宽。说明 GPU 的 L2 大小、缓存命中和重复工作集如何改变结果。推导前先用 `nvidia-smi` 及工具实际设备信息确认运行环境。

## 7. Research Extension

将 NVIDIA 转置例子的 shared memory tile 画成「连续全局读 → 片上重排 → 连续全局写」。下一课会用 tile 与 barrier 理解其中同步的必要性。更远处可对照 Triton layout 和编译器的循环映射，研究改变数据布局与改变 lane 映射分别何时更划算。

## 8. Assessment

验收条件：独立手算下列前六题中的至少五题，正确运行 CPU 测试，并解释为何 GPU 验证与个人学习状态独立。当可以访问 GPU 时，再提交设备、参数和输出；只有 CPU 时给出完整的可复现实验计划。

1. 一个完整 warp 连续读取对齐的 FP32 地址，扇区数和唯一有用字节各是多少？
2. 起始地址整体偏移 4 B 后，扇区数为何变化？
3. stride=4 时 lane 31 的字节偏移是多少？扇区数是多少？
4. 仅有 lanes 0–2 活跃，offset=7、stride=1 时触及哪些扇区？
5. 如果 row-major 矩阵每行的实际跨度是 64 个 FP32，相邻 lane 取同列不同行，地址差是多少？
6. N=65、B=32 时有几个块？最后一个块有多少有效线程？
7. 本课 stride=2 时第二个 warp 读取的前三个元素索引是什么？
8. 为什么 stride=8 与 stride=32 在该模型下可有相同扇区数？
9. 本课 N 个元素的读写逻辑字节数怎么计算？
10. 若 L1 的读取 Sectors/Req 上升而 DRAM 读字节变化不明显，该检查什么？

<details>
<summary>参考答案</summary>

1. 4 个扇区与 128 B。
2. 地址 4–131 B 覆盖扇区 0–4，共 5 个。最后一个元素越过原来的 128 B 边界。
3. 496 B。每扇区覆盖两个被访问元素，合计 16 个扇区。
4. 元素位于 28、32、36 B，触及扇区 0 和 1。
5. 64 × 4 = 256 B。
6. 3 个块，末块仅 1 个有效线程。
7. 1、3、5。该 warp 读取第 0 个 tile 的第 1 列。
8. 相邻 lane 的起始地址至少相隔 32 B，每个活跃 lane 落入不同扇区。扇区距离仍可能不同。
9. N 次读加 N 次写，每项 4 B，共 8N B。
10. 检查其他 warp 对相同扇区的复用、L1/L2 命中率、实际发出的内存请求及 profiler 的控制变量。

</details>

完成至少一道 [开放性研究题](research_questions.md) 的实验设计，并用 [参考资料](references.md) 核对记不清的定义。
