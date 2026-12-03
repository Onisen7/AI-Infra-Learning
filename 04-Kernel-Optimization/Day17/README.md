# Day 17 · Register Tiling 与每线程多输出

基于 [Day 16](../Day16/README.md) 的 shared memory 基线，在一个线程里重用 B 的元素，分别累积 1、2 或 4 个输出。当前 **GPU validation pending**。

## 1. Knowledge Framework

理解 Thread Tile、寄存器压力和 spill，能解释增加每线程输出时 tile 覆盖、shared memory 和 grid 的变化。在实际 GPU 上测资源和延迟并保留原始记录。

### 学习时间安排

| 环节 | 时间 | 产出 |
|---|---:|---|
| 回顾 shared tiling 和线程映射 | 70 分钟 | 绘制四行由一线程写回的布局 |
| 计算复用与寄存器 | 75 分钟 | 推导本地中间量与共享需求 |
| 源码追踪 | 45 分钟 | 找到每线程累加数组和循环 |
| 模型和 CUDA 实作 | 100 分钟 | 覆盖部分 thread tile |
| 资源与性能实验 | 80 分钟 | 比较 `ptxas` 资源日志及 GPU 时间 |
| 自测 | 35 分钟 | 根据测量解释一次权衡 |

必做 405 分钟（6 小时 45 分钟）。选做 45 分钟，观察 occupancy 或 spill。

## 2. Fundamentals

本课固定 16×8 个线程、K tile=8。令 R=RowsPerThread，则 block 输出 tile 是 8R 行×16 列。线程 (ty,tx) 负责该 tile 内从 ty×R 开始的连续 R 行，列为 tx。

```text
R=4, ty=1, tx=3
  (4,3), (5,3), (6,3), (7,3) 共享 B[p,3]
  每项分别使用 A[4,p] 到 A[7,p]
```

一个内层步骤从 shared memory 读一个 B 值供 R 次 FMA，A 读取仍按输出行变化。R 个独立累加器可增加指令级并行机会，也提高 register pressure（寄存器压力）。**Spill（寄存器溢出）** 指编译器将一部分值放到 local memory。仅凭代码出现局部数组无法判断实际放置，需要看编译器报告或设备指标。

## 3. Prerequisites

复习 [Day 16 的 K tile 和两道 barrier](../Day16/README.md)，并用 [Day 5 的 warp 映射](../../01-GPU-Architecture/Day05/README.md) 解释同一 warp 跨两个 ty 的情况。固定 R=4 时，共享内存需求为 `(32×8+8×16)×4=1536` 字节。

## 4. Source Code Analysis

在 [SGEMM_CUDA 的 1D blocktiling](https://github.com/siboehm/SGEMM_CUDA/blob/5a7dcc513d951ba764d51bc9d587b3163f3a894d/src/kernels/4_kernel_1D_blocktiling.cuh) 追踪 `threadResults`、一项 B 值如何在内循环复用，以及何时将每项结果写回。阅读本课 [register_tiled.cuh](examples/register_tiled.cuh) 的 A 扁平循环、B 单次装载和每项尾部判断。

## 5. Project Practice

[CPU 模型](examples/register_model.py) 验证每个输出都由一个线程负责，并用 Day 15 oracle 对拍。GPU 版用 CUDA C++17、nvcc 和原有事件计时。有 NVIDIA GPU 时运行以下命令，或用 [Colab Notebook](experiments/day17_colab.ipynb)。

```bash
python -B 04-Kernel-Optimization/Day17/examples/register_model.py
python -B -m unittest discover -s 04-Kernel-Optimization/Day17/tests -v
mkdir -p build/day17
nvcc -O3 -std=c++17 -lineinfo -Xptxas=-v 04-Kernel-Optimization/Day17/examples/sgemm_register.cu -o build/day17/sgemm_register 2> build/day17/ptxas.txt
./build/day17/sgemm_register --check
./build/day17/sgemm_register > build/day17/sgemm-register.csv
```

## 6. Experimental Research

用同一套 CPU 参考和事件计时比较 tiled_16、register_1/2/4。固定 block_x、block_y 和 tile_k，变化 R 会同时改变输出 tile 行数及 block 数。[实验报告](experiment_report.md) 提供解释边界与日志口径。

## 7. Research Extension

二维 register tiling 能同时重复使用 A 与 B。移植之前先算每线程的输出个数和 B/A 子段缓存个数，观察 register pressure 再改 shape。

## 8. Assessment

验收条件为 CPU 测试通过，独立答对八题中至少六题，并能从资源日志解释一次 spill 或保留 GPU Pending。

1. R=2 时 thread block 输出多少行、多少列？
2. R=4、ty=3 时线程从 tile 的哪一行写？
3. 每次 p 迭代复用的是哪一个 B 值？
4. 一个线程需要多少逻辑累加器？
5. K=9、tile_k=8 执行几轮？
6. M=33、R=4 时第二个 y block 有几行有效？
7. 从源代码能确定使用的物理寄存器数吗？
8. 哪种证据能证明编译器生成了 spill？

<details>
<summary>参考答案</summary>

1. 16 行、16 列。
2. 第 12 行，零开始。
3. B[p,col]。
4. R 个。
5. 两轮。
6. 只有第 32 行有效。
7. 还需检查编译器、目标架构及具体特化。
8. 相应 kernel 的 ptxas spill load/store 报告或设备指标。

</details>

继续阅读 [研究题](research_questions.md) 和 [原始资料](references.md)。
