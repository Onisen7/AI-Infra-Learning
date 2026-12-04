# Day 11 · Naive transpose

目标为测试非方阵、两个 block size，以及读连续和写连续两种线程映射。GPU 编译与实测为 **GPU validation pending**。

## 1. Knowledge Framework

完成后能手算输入到输出的地址、为不同映射计算 grid，并用守卫槽找出潜在的尾块和物理行距错误。前置是 [Day 10 二维索引](../Day10/README.md) 与 [Day 3 合并访问](../../01-GPU-Architecture/Day03/README.md)。若尚未完成 Day 10，先计算 3×5 矩阵的输入、输出行数和物理地址。

### 学习时间安排

| 环节 | 时间 | 产出 |
|---|---:|---|
| 前置复查与手算 | 50 分钟 | 两种 grid 与一个元素的地址 |
| 理论与布局 | 70 分钟 | 读写两个方向的 lane 映射 |
| 上游源码 | 45 分钟 | 标出转置赋值和连续的一侧 |
| CPU/GPU 实践 | 105 分钟 | 对拍矩形、边界和守卫 |
| 实验及分析 | 70 分钟 | 对照两组 block 与形状 |
| 拓展与验收 | 60 分钟 | 自测和一项可复现预测 |

必做共 400 分钟（6 小时 40 分钟）。进阶用约 40 分钟分析 profiler 或画出 shared-memory tile 的重排。

## 2. Fundamentals

(R×C) 的输入转置为 (C×R)，逻辑映射是 `T[c,r]=A[r,c]`。行优先使用输入 `A[r*lda+c]` 和输出 `T[c*ldt+r]`，lda 至少为 C，ldt 至少为 R。

```text
read-major:  (x,y)=(c,r) → 读 A[r*lda+c] 连续 → 写 T[c*ldt+r] 跨行
write-major: (x,y)=(r,c) → 读 A[r*lda+c] 跨行 → 写 T[c*ldt+r] 连续
```

两种都是直接转置，`threadIdx.x` 变化快。比较的是在相同 y 且 x 连续的一段 lane 内的步长。用 32×8 时每个完整 warp 对应一个线程行；用 16×8 时一个完整 warp 覆盖两个线程行。末块活跃 lane 和行地址对齐会影响实际 sector。

例如 73×130、block=(16,8)。read-major 的 grid 是 (9,10)，输入右下尾块有效 2 列 1 行。write-major 的 grid 是 (5,17)，输出右下尾块有效 9 列 2 行。先取转置的逻辑 shape，再对每个轴独立向上取整。

## 3. Prerequisites

复查 [行优先布局](../../knowledge-base/cpp/row-major-layout.md) 和 [合并访问](../../knowledge-base/gpu/global-memory-coalescing.md)。区分元素、字节和 sector。例子中 `lda=C+3`、`ldt=R+7`，因此把逻辑宽度当作物理行距会在第二行送入错误地址。

## 4. Source Code Analysis

[NVIDIA 官方转置样例](https://github.com/NVIDIA-developer-blog/code-samples/blob/1c96aecd493aad0a8d1b4b64ddf12bc430af63c2/series/cuda-cpp/transpose/transpose.cu) 的 `transposeNaive` 让线程的 x 对应输入列，连续读入但跨行写出。样例的 `transposeCoalesced` 在片上重排，在不同阶段使用合适的连续方向。本课 [CUDA 实现](examples/transpose.cu) 对照两个不经过共享内存的模板实例，在主机选择各自的 grid，kernel 仅对有效 `row/col` 读写。

## 5. Project Practice

先运行 [CPU 模型](examples/transpose_model.py) 与测试。2×3 的输入逻辑行 `[1,2,3]` 和 `[4,5,6]` 转置后应为 `[1,4]`、`[2,5]`、`[3,6]`，padding 不应改变。GPU 路径需要 nvcc、C++17、NVIDIA GPU，也可使用 [Colab Notebook](experiments/day11_colab.ipynb)。

```bash
python -B 02-CUDA-Basics/Day11/examples/transpose_model.py
python -B -m unittest discover -s 02-CUDA-Basics/Day11/tests -v
mkdir -p build/day11
nvcc -O3 -std=c++17 -lineinfo 02-CUDA-Basics/Day11/examples/transpose.cu -o build/day11/transpose
./build/day11/transpose --check
./build/day11/transpose > build/day11/day11-gpu.csv
```

## 6. Experimental Research

固定 73×130 与 1024×1537 两个形状，每个形状对照两种方向及 16×8、32×8。计时只包括 CUDA kernel。对读写使用 `8RC` 作为相同逻辑字节量，实际 DRAM 流量需另采。见 [实验报告](experiment_report.md)。

## 7. Research Extension

对照 [Day 4 的 shared memory](../../01-GPU-Architecture/Day04/README.md)，画出如何把两边的跨步地址转化为共享 tile 内的数据重排。考虑仅改变张量的 strides 与真正移动数据的差别，写出后续 kernel 的调用条件。

## 8. Assessment

验收条件为独立答对前六题中的至少五题、通过 CPU 测试，并解释一组实验对照的变量。

1. 73×130 的转置 shape 是什么？
2. 对 3×5、lda=8、ldt=10，(r,c)=(2,4) 的输入、输出物理下标分别是多少？
3. read-major 的 x 对应哪个逻辑坐标？
4. write-major 的哪一侧在同一线程行连续？
5. 16×8 的完整 warp 覆盖几个线程行？
6. 为什么只测方阵和紧密布局不足？
7. 设备 event 测量包括 H2D 和 D2H 吗？
8. CUDA 输出匹配 CPU，但计时两版相近时如何继续？

<details>
<summary>参考答案</summary>

1. 130×73。
2. 输入 20，输出 42。
3. 输入列 c。
4. 输出写回。
5. 两个线程行。
6. 交换维度与错用逻辑宽度作 ld 的错误都可能被掩盖。
7. 本课两类拷贝均在计时外。
8. 重复两种形状，核对读写请求、缓存命中、时钟与采样波动。

</details>

完成一道 [研究题](research_questions.md)，并用 [参考资料](references.md) 核对分析术语。
