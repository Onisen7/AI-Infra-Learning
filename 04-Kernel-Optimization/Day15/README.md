# Day 15 · 朴素 FP32 SGEMM 基线

用每线程一个输出的 CUDA 实现计算两个矩形矩阵的乘积。统一 CPU 对拍、设备计时和运行配置，作为后续优化的基线。当前 **GPU validation pending**。

## 1. Knowledge Framework

给定 A[M,K]、B[K,N]，能从二维坐标写出行主序下标、解释逐线程乘加、设计包含 M/N/K 尾部的正确性测试，并从设备时间换算有效 GFLOP/s。选做和 cuBLAS 对照。

### 学习时间安排

| 环节 | 时间 | 产出 |
|---|---:|---|
| 矩阵乘法与索引 | 75 分钟 | 手算一组矩形乘积 |
| CUDA 实现与上下界 | 75 分钟 | 标注线程、输入地址和输出坐标 |
| 开源源码 | 55 分钟 | 对比线程坐标及矩阵布局 |
| CPU/GPU 实操 | 105 分钟 | 完成对拍及 benchmark |
| 数据解释 | 60 分钟 | 换算 GFLOP/s 和误差 |
| 验收 | 40 分钟 | 自测并记录基线 |

必做 410 分钟（6 小时 50 分钟）。选做 45 分钟，检查 cuBLAS 的列主序和 math mode。

## 2. Fundamentals

A 的每行与 B 的每列做点积。对 C[row,col]，第 p 次项用 `A[row*K+p]` 和 `B[p*N+col]`。内层循环遍历 K。相邻 x 线程处理相邻输出列，因此在固定 p 且相邻 lane 属于同一输出行时，B 的访问连续，A 的值重复。基线让各线程自行取数，后续可以显式加载并共享 tile。

```text
A = [[1,2,3], [4,5,6]]
B = [[7,8], [9,10], [11,12]]
C[1,0] = 4×7 + 5×9 + 6×11 = 139
```

SGEMM 指单精度通用矩阵乘法，数学式为 C←αAB+βC。本课设置 α=1、β=0。性能采用惯例 2MNK 个有效浮点操作，FMA 计 2 个。GPU 相同输入的累计顺序、舍入和融合方式可改变低位。

## 3. Prerequisites

先做 [Day 10 的行主序索引](../../02-CUDA-Basics/Day10/README.md)，再复习 [Day 11](../../02-CUDA-Basics/Day11/README.md) 的 `threadIdx.x` 与列方向。由 M=17、N=23 和 block=(16,16) 推出 grid=(2,2)。最后一个 block 的许多线程越过逻辑输出边界，需要判断 `row < M && col < N`。

## 4. Source Code Analysis

在 [SGEMM_CUDA 的 1_naive.cuh](https://github.com/siboehm/SGEMM_CUDA/blob/d668922980d06f4263a6b34201ab50ab28149af4/src/kernels/1_naive.cuh) 追踪 `sgemm_naive` 中的 x/y 映射、内积以及 α 与 β。原版 x 映射到行，本课 `threadIdx.x` 映射到列，让横向线程遍历 B、C 的相邻列。入口及 launch 见 [sgemm_baseline.cu](examples/sgemm_baseline.cu)。单线程逻辑见 [sgemm_naive.cuh](examples/sgemm_naive.cuh)。

## 5. Project Practice

在 [CPU 模型](examples/sgemm_model.py) 中运行手算样例和矩形网格。CUDA 代码使用双精度累计作参考，比较每个输出，保留输入规模与误差。CUDA 路径需要支持 C++17 的 nvcc 和 NVIDIA GPU。也可用 [Colab](experiments/day15_colab.ipynb)。

```bash
python -B 04-Kernel-Optimization/Day15/examples/sgemm_model.py
python -B -m unittest discover -s 04-Kernel-Optimization/Day15/tests -v
mkdir -p build/day15
nvcc -O3 -std=c++17 -lineinfo 04-Kernel-Optimization/Day15/examples/sgemm_baseline.cu -o build/day15/sgemm_baseline
./build/day15/sgemm_baseline --check
./build/day15/sgemm_baseline > build/day15/sgemm-naive.csv
```

## 6. Experimental Research

默认矩阵为 (M,N,K)=(127,251,65) 和 (256,256,256)。记录相同输入和设备下的中位 kernel 时间、有效 GFLOP/s、通过的误差限及最大绝对误差。计时排除输入拷贝、参考结果、内存分配和输出拷贝。[实验报告](experiment_report.md) 给出精确口径和可选 cuBLAS 命令。

## 7. Research Extension

如果每个输出需要读取 K 个 A 值与 K 个 B 值，按源代码可推得读取请求量。Warp 广播、cache 命中与重复访问合并都会改变 DRAM 流量。下一课用 shared memory 复用 tile，再分辨硬件观测与教学估算。

## 8. Assessment

验收条件为 CPU 测试通过，能手算给定小矩阵，八题至少答对六题。具备 GPU 时再提交一次通过校验的设备时间记录。

1. A、B、C 各有多少行和列？
2. A[row,p] 的线性下标是什么？
3. B[p,col] 的行距是什么？
4. 怎样让相邻 x 线程写相邻 C 输出？
5. 如果 K 为 19，要做多少次内积迭代？
6. 按 2MNK 记操作数，20×30×40 对应多少有效 FLOP？
7. 为什么可选 cuBLAS 的参数顺序会交换 A 和 B？
8. 两个正确 FP32 实现是否必须逐 bit 相同？

<details>
<summary>参考答案</summary>

1. A[M,K]，B[K,N]，C[M,N]。
2. row×K+p。
3. N 个元素。
4. 用 x 表示列，y 表示行。
5. 19 次。
6. 48,000。
7. cuBLAS 按列主序观察现有内存。这些 buffers 的解释是转置，Cᵀ=BᵀAᵀ。
8. 可能出现加法顺序、FMA 和舍入导致的误差差异。应注明精度设置并设置合适的容差。

</details>

继续完成 [研究题](research_questions.md)，参考 [官方及原始项目资料](references.md)。
