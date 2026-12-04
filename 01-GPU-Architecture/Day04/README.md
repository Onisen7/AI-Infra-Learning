# Day 4 · Shared Memory 与 barrier

学习者完成状态见 [课程进度](../../PROGRESS.md)。本地 CPU 练习可独立运行，CUDA 实机编译、同步检查和性能测量为 **GPU validation pending**。

## 1. Knowledge Framework

这一课用三点 stencil（邻域运算）回答两个问题：怎样让一个线程消费同一块中由其他线程准备的数据？为什么把数据放到 Shared Memory 之后，还要检查同步和地址布局？

- 能为一维数据画出 tile、左右 halo（边界邻居）和 producer–consumer 的两阶段执行顺序。
- 能把朴素的全局内存实现改成用 shared memory 交换相邻值的 CUDA kernel，并验证单元素、跨块边界和最后一个部分块。
- 能手算标量 FP32 下的 bank 冲突，解释为什么列访问的 pitch 从 32 改成 33 会改变地址映射。
- 能用同输入和计时口径比较两个 kernel，并区分源码级读次数、缓存行为和实测时间。

前置课程为 [Day 2 的线程索引和 Warp](../Day02/README.md) 与 [Day 3 的全局访存](../Day03/README.md)。开始前先手算 N=129、B=128 的末块有效线程，再解释 32 个 lane 对齐连续读 FP32 为什么覆盖 4 个全局内存扇区。若还没完成 Day 3，先运行它的 CPU 地址模型核对结果。

### 学习时间安排

| 环节 | 时间 | 学习产出 |
|---|---:|---|
| 前置复查与问题拆解 | 30 分钟 | 算出末块和越界位置 |
| 原理与手算 | 70 分钟 | 画出 halo 和 barrier 前后的读写 |
| 按需补齐基础 | 35 分钟 | 区分块内线程下标和全局下标 |
| 阅读上游代码 | 45 分钟 | 标注转置例子的读写方向与 bank |
| 项目实践 | 90 分钟 | 本地 CPU 测试；可用时做 GPU 正确性检查 |
| 实验设计与记录 | 60 分钟 | 核算读次数，准备对照表 |
| 研究拓展 | 30 分钟 | 解释资源占用与潜在收益 |
| 验收 | 45 分钟 | 自测和一道研究题的实验方案 |

必做 **405 分钟（6 小时 45 分钟）**。进阶选做约 45 分钟，比较 padding 或使用 Compute Sanitizer 检查共享内存读写。

## 2. Fundamentals

### 块内交换和 barrier

CUDA 的 `__shared__` 声明普通线程块可共同访问的片上存储。每个 block 有各自的 tile 实例，生命周期随 block。本课中第一个 warp 和最后一个 warp 都可能参与填充，读取阶段需要 `__syncthreads()`。它在块内同步线程，并使此前相应的内存写入对块内线程可见。线程块相互独立，不能用这条 barrier 同步其他 block。

考虑输入 `[1, 2, 3, 4, 5]`、B=3。每个输出是左右邻居与本元素之和，数组两端补零。每个块加载 B 个中心槽位，再加载左右各一个 halo。中心槽位 `t+1` 属于块内线程 `t`，读地址为 `t, t+1, t+2`。

```text
输入下标         0   1   2 | 3   4   (越界)
输入数据         1   2   3 | 4   5       0

共享槽位        [0] [1] [2] [3] [4]
块 0 写阶段       0   1   2   3   4    左端补零，右 halo 来自 input[3]
块 1 写阶段       3   4   5   0   0    左 halo 来自 input[2]，无效中心槽为零
                 ----- __syncthreads() -----
块 0 输出             3   6   9        各读三个连续共享槽
块 1 输出            12   9            只有两个有效线程写结果
```

最后一个合法线程可能读取由越界线程置零的相邻中心槽。因而本例先用条件保护全局读取并初始化共享槽，所有线程到达同一 barrier，之后用条件保护写回。把 barrier 放进末块中只有部分线程满足的条件，会造成不一致参与。若循环中同一块立即复用共享 tile，还要分析前一轮读取何时结束，以免下一轮写入提前覆盖。

### Shared Memory bank 对比

对本课的 32 个 bank、标量 FP32 教学模型，令线性 32 位字下标为 `w`，bank 号用 `w % 32` 推导。对一条 warp 指令，同 bank 内不同字会竞争服务。同址读取可广播，不产生 32 个不同字的冲突。不同线程写同址需要单独保证同步或原子语义。

| 固定一个 warp，每个 lane 做一次读取 | 线性字下标 | 模型结果 |
|---|---|---|
| 同行取相邻列 | `row * pitch + lane` | 32 个 bank 各一个字 |
| 同列，pitch=32 | `lane * 32 + col` | 一个 bank 中有 32 个不同字 |
| 同列，pitch=33 | `lane * 33 + col` | bank 号随 lane 递增，回绕后各一个字 |
| 所有 lane 读同一个字 | 固定下标 | 同址广播 |

这是共享内存的一条指令模型。全局内存的 32 B sector 是另一层的分析单位。源代码中的多个 load 应分别分析，无需把三条访存合成一次请求。

## 3. Prerequisites

- 用 [数组与指针](../../knowledge-base/cpp/arrays.md) 表达连续布局。一维下标用 `blockIdx.x * blockDim.x + threadIdx.x`，相邻块重复读取原输入中的 halo。
- 用 [Warp 与 Lane](../../knowledge-base/gpu/warp.md) 判断不同线程在哪个调度组内，再用 [Shared Memory 与 barrier](../../knowledge-base/gpu/shared-memory.md) 区分块内顺序和 bank 映射。
- 复查 [全局内存合并访问](../../knowledge-base/gpu/global-memory-coalescing.md)。本课两个 kernel 的相邻线程通常访问近邻全局地址，主要实验变量是共享暂存及数据复用。

## 4. Source Code Analysis

对照 NVIDIA 的固定版本 [transpose.cu](https://github.com/NVIDIA-developer-blog/code-samples/blob/1c96aecd493aad0a8d1b4b64ddf12bc430af63c2/series/cuda-cpp/transpose/transpose.cu) 中的两个函数：

| 函数 | 看什么 |
|---|---|
| `transposeCoalesced` | 线程先把全局输入放进共享 tile，再到达 `__syncthreads()`。交换输出块坐标之后，读共享数组的索引顺序反转，用于把转置结果连续写回。 |
| `transposeNoBankConflicts` | 保持逻辑 tile 和转置结果，给物理行长加一列。列方向相邻 lane 的字跨度从 32 变为 33，bank 映射因此分散。 |

[本课实现](examples/shared_stencil.cu) 把这种两阶段交换缩小到一维。朴素版本从 global memory 直接读取左、中、右元素。tiled 版本在写阶段让每个线程初始化一个中心槽，块首尾线程另外填 halo，随后统一同步，再读取三个共享槽。一个块的最后一个元素要读下一个块对应的原始输入，直接从只读的全局输入取即可。每个块写自己的输出区间。

## 5. Project Practice

从仓库根运行 [CPU 模型](examples/shared_memory_model.py) 与 [边界测试](tests/test_shared_memory_model.py)。Python 3.10+，使用标准库。先用 `--block-size 3` 重现图例，再改成 1，检查同一个线程需要提供哪两个 halo。

```bash
python -B 01-GPU-Architecture/Day04/examples/shared_memory_model.py --block-size 3
python -B 01-GPU-Architecture/Day04/examples/shared_memory_model.py --block-size 1
python -B -m unittest discover -s 01-GPU-Architecture/Day04/tests -v
```

使用 [Colab Notebook](experiments/day04_colab.ipynb)，或在配有 NVIDIA GPU 与 nvcc 的运行时运行以下命令。`--check` 逐项对拍输出并报告结果，省去事件计时。若输出错误，先按报告的索引定位端点、块边界或末块，再核对共享槽的写者。

```bash
mkdir -p build/day04
nvcc -O3 -lineinfo -std=c++17 01-GPU-Architecture/Day04/examples/shared_stencil.cu -o build/day04/shared_stencil
./build/day04/shared_stencil 129 both --check
./build/day04/shared_stencil 4194304 both > build/day04/day04-gpu.csv
```

进阶练习用 CPU bank 模型验证 pitch=32 与 33，再解释为什么 padding 会额外占用 128 B（32 行，每行加一个 FP32）。核对两种布局后，在可用的 GPU 环境考虑比较转置示例中的两个 kernel。

## 6. Experimental Research

见 [实验报告](experiment_report.md)。两版使用相同的输入、输出、block size 和数据类型。N≥1 时，朴素版的源码模型有 `3N−2` 次全局读取。设块数 T=ceil(N/B)，tiled 版有 `N+2(T−1)` 次全局读取，后者还有共享加载、存储和 barrier。比如 N=129、B=128 时，朴素版理论读取 385 次，tiled 版理论读取 131 次，二者各写 129 次。计时需检查缓存复用与同步开销何时抵消读取减少的收益。

完成 CPU 路径后，可用 Compute Sanitizer 的 memcheck、racecheck、synccheck 检查不同类型的问题。仅在可用 GPU 上执行并归档真实日志。CPU 的阶段模型用来验证索引、交换顺序和解析假设。

## 7. Research Extension

读过转置后，比较把 shared memory 用于重排地址与用于复用邻居。在卷积、矩阵乘法和归约中，tile 大小会同时影响重用次数、shared memory 用量和可驻留的块数。Day 5 可进一步区分普通分支开销、warp 分歧和需要全块参与的同步。若将交换限制在单个 warp，研究 shuffle 或 `__syncwarp()` 的范围和参与线程条件。

## 8. Assessment

验收条件：手算 N=5、B=3 两个块的共享槽值与结果，正确完成本地 CPU 测试，并能说明为什么最终写回条件放在 barrier 之后。完成下面前六题中至少五题，再给出一道研究题的实验方案。

1. N=129、B=128 启动几个块？第二个块有多少个输出线程？
2. N=5、B=3 的块 1，左 halo 和两个有效中心槽各是什么值（输入为 1 到 5）？
3. 线程 t 对应哪个中心槽？读哪三个共享槽？
4. 为什么最后一个有效线程的相邻中心槽可能由越界线程负责写入？
5. `__syncthreads()` 能否协调两个不同块的先后顺序？
6. pitch=32、列号为 5 时，lane 0 与 lane 31 的 bank 号是多少？
7. 将 pitch 改为 33 后，这两个 lane 的 bank 号如何变化？
8. 所有 lane 读同一个 FP32 字时，为什么与同 bank 内不同字的冲突有别？
9. N=129 时，为什么 tiled 版的源码模型有两次额外 halo 读取？
10. 如果 tiled 版耗时反而增加，哪些证据可帮助解释？

<details>
<summary>参考答案</summary>

1. 两个块。第二个块仅一个线程输出。
2. 左 halo 为 3，两个中心槽为 4 和 5。
3. 中心槽为 t+1，读 t、t+1、t+2。
4. 最后一块可能只填了一部分输入。赋零后的下一中心槽提供数组外边界值。
5. CUDA 块级 barrier 的参与范围是本块。独立块要用其他同步方式，例如分 kernel 且保证执行顺序。
6. 两者都是 5，但访问不同字。
7. lane 0 是 5，lane 31 是 (31+5) % 32 = 4。
8. 同字读取可广播。不同字竞争同一个 bank。
9. 第一个块额外读右 halo，第二个块额外读左 halo。每个内部块边界会产生一对 halo 读取。
10. 对照全局实际流量、缓存命中、访存指令与 barrier 开销，并使用 Nsight Compute 检查资源和调度情况。

</details>

进一步完成 [开放性研究题](research_questions.md)，并查阅 [上游参考资料](references.md)。
