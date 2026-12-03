# Day 10 · 二维索引

课程与个人状态见 [进度](../../PROGRESS.md)。真实 CUDA 编译、运行验证与相关测量为 **GPU validation pending**。

## 1. Knowledge Framework

- 能从二维 grid 和 block 恢复每个线程的 row 与 col。
- 能正确处理矩形、带 padding 且 A/B/C 物理行距不同的布局。
- 能从 CPU 对拍和守卫槽判断尾块是否越界。

前置是 [Day 8 的一维 launch](../Day08/README.md)、[Day 9 的显式拷贝与同步](../Day09/README.md) 及 [Day 3 的相邻 lane 访存](../../01-GPU-Architecture/Day03/README.md)。先写出一维索引，再将同一思路独立用于两个轴。

### 学习时间安排

| 环节 | 时间 | 产出 |
|---|---:|---|
| 前置复查 | 30 分钟 | 手算一个上一课的边界 |
| 原理 | 65 分钟 | 图解数据路径和控制条件 |
| 基础补齐 | 35 分钟 | 写出关键公式并核对单位 |
| 源码阅读 | 45 分钟 | 标记 upstream 与本课的职责 |
| 实践 | 85 分钟 | 实现矩形矩阵加法，验证物理行跨距和两维尾块 |
| 实验研究 | 65 分钟 | 写对照、结果记录和局限 |
| 拓展 | 30 分钟 | 提出可验证的改进 |
| 验收 | 40 分钟 | 完成自测与一个研究题方案 |

必做 395 分钟（6 小时 35 分钟）。选做约 45 分钟，复现实验报告中的拓展条件。

## 2. Fundamentals

row-major（行优先）缓冲中，addr(row,col) 对应元素索引 `row*ld+col`。ld 是以元素计的物理行距，也常称 leading dimension。紧密存储时 ld=cols，含 padding 时 ld 可以更大。A、B、C 的 ld 可分别不同。

```text
block.x → col     col = blockIdx.x * blockDim.x + threadIdx.x
block.y → row     row = blockIdx.y * blockDim.y + threadIdx.y
合法位置         row < rows 且 col < cols
三个地址         row*lda+col | row*ldb+col | row*ldc+col
```

N 行 M 列的数据用 block=(16,8)，grid.x=ceil(M/16)，grid.y=ceil(N/8)。73×130 的矩阵需要 grid=(9,10)，最后一个角块中只有一行两列有效。若错误地使用 `row < cols`，方阵可能恰好掩盖问题。若错误地使用 `row*cols+col`，紧密存储测试也可能漏掉 stride 错误。

二维 block 中 threadIdx.x 变化最快。16×8 的一个完整 warp 包含两个长度为 16 的行段，邻近线程优先访问同一逻辑行的连续元素。实际全局事务还受物理 ld 与对齐影响。

## 3. Prerequisites

读 [行优先与 leading dimension](../../knowledge-base/cpp/row-major-layout.md)、[数组](../../knowledge-base/cpp/arrays.md) 和 [合并访问](../../knowledge-base/gpu/global-memory-coalescing.md)。传参时区分字节、元素与逻辑下标。

## 4. Source Code Analysis

[NVIDIA matrixMul.cu](https://github.com/NVIDIA/cuda-samples/blob/5443602d89ed99aede2e4b7bf329daddeadb320e/cpp/0_Introduction/matrixMul/matrixMul.cu) 的 `MatrixMulCUDA` 使用 tx/ty 并通过 `wB * ty + tx` 计算输出 tile 内行列偏移。[本课矩阵加法](examples/matrix_add.cu) 只做逐项加法，把连续 x 映射到 col，并独立传入三个 ld；不需要 shared memory 交换。

## 5. Project Practice

先用 CPU 模型手算 2×3，ldA=4、ldB=5、ldC=4。第一行输出应为 `[6,1,4]`，第二行为 `[2,5,7]`，两行 padding 与末尾守卫保持原值。真实 GPU `--check` 覆盖方阵边界、窄矩形和双方向尾块。

从仓库根运行 [本地模型](examples/matrix_model.py) 和 [CUDA 示例](examples/matrix_add.cu)。CPU 需要 Python 3.10+，GPU 路径需要 NVIDIA GPU、nvcc 和 C++17，或使用 [Colab Notebook](experiments/day10_colab.ipynb)。

```bash
python -B 02-CUDA-Basics/Day10/examples/matrix_model.py
python -B -m unittest discover -s 02-CUDA-Basics/Day10/tests -v
mkdir -p build/day10
nvcc -O3 -std=c++17 -lineinfo 02-CUDA-Basics/Day10/examples/matrix_add.cu -o build/day10/matrix_add
./build/day10/matrix_add --check
./build/day10/matrix_add > build/day10/day10-gpu.csv
```

先保存 GPU 型号、驱动与 nvcc 版本。若对拍报错，按最小失败尺寸重跑 `--check` 并核对本课边界。

## 6. Experimental Research

固定 block=(16,8)，比较 73×130 与 257×513 的正确性和用时。以逻辑 12×rows×cols B 为分子估计带宽，另讨论 padding 对合并访问的影响。见 [实验报告](experiment_report.md)。

## 7. Research Extension

Day 11 的转置会互换输出 row 和 col，需要按输出形状重新计算 ld。改变 block.x 并保持线程总数相同时，可观察 warp 跨行方式怎样影响读写。

## 8. Assessment

验收条件为前六题至少答对五题、本地 CPU 测试通过，并能写出一项可复现实验。GPU 运行条件具备时，再附实机日志与原始 CSV。

1. row-major 下标怎么求？
2. 物理行距何时不同于列数？
3. 73×130 的 grid 是多少？
4. 右下角 block 有几个有效线程？
5. ldC=137 时位置 (2,3) 的元素下标？
6. 为什么要独立传三个 ld？
7. 如何验证 padding 没被写？
8. 为什么只测方阵可能漏错？

<details>
<summary>参考答案</summary>

1. row*ld+col。
2. 有 padding、切片或 pitched 分配时。
3. (9,10)，x 对应列，y 对应行。
4. 2，一行两列。
5. 277。
6. 三个缓冲区的物理布局可以不同。
7. 先填哨兵，D2H 后逐项检查行尾和末尾守卫。
8. 颠倒 rows/cols 时方阵范围相同。

</details>

继续 [开放性研究题](research_questions.md)，需要查证时看 [上游资料](references.md)。
