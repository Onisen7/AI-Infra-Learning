# Day 16 · Shared Memory 分块 SGEMM

在 [Day 15 的基线](../Day15/README.md) 上比较两个 tile 形状。通过 cooperative load 把 A、B 的子块放入 shared memory，再在一个 block 内复用。当前 **GPU validation pending**。

## 1. Knowledge Framework

能说明每个 tile 覆盖的输出及 K 区间、在任意矩形中生成有效地址、解释两个 barrier 保护的阶段，并估算完整 tile 的 global load 请求量。

### 学习时间安排

| 环节 | 时间 | 产出 |
|---|---:|---|
| 复习 GEMM 索引 | 60 分钟 | 画出 A、B、C 子矩阵 |
| 分块、尾部和同步 | 90 分钟 | 手算两次加载及更新 |
| 源码追踪 | 50 分钟 | 标注两个 barrier |
| 模型与设备实践 | 95 分钟 | 完成矩形对拍 |
| 性能实验 | 80 分钟 | 比较 tile=8、16 与基线 |
| 验收 | 35 分钟 | 解释边界与估算限制 |

必做 410 分钟（6 小时 50 分钟）。选做 40 分钟，比较实际设备事务数。

## 2. Fundamentals

一个 T×T 输出块沿 K 每次前进 T，分别加载 T×T 的 A 和 B。每个线程各加载 1 个 A 和 1 个 B 元素。第一个块级 barrier 等待所有加载，第二个 barrier 等待所有读取完成。外缘线程仍参与加载和同步。超出逻辑输入时写 0，最终仅有效线程写回。

```text
一次 K tile：加载 As 与 Bs → barrier → As[ty,p] × Bs[p,tx] → barrier
下次 K tile：复用两个共享数组 → …
```

在一个完整 tile 步里，朴素线程请求的逻辑输入总数为 2T³，分块合作加载为 2T²。T=16 时分别是 8192、512 个 FP32 元素。对应 32,768 和 2,048 字节是源代码请求量的模型。是否命中缓存或合并到较少事务需要设备观测。

## 3. Prerequisites

复习 [Shared Memory 与 barrier](../../knowledge-base/gpu/shared-memory.md)、[Day 10 二维索引](../../02-CUDA-Basics/Day10/README.md) 和 [Day 15 行主序](../Day15/README.md)。测试 M=17、N=23、K=19、T=16 时，沿 K 最后一个 tile 仅有前 3 个元素有效。

## 4. Source Code Analysis

阅读 [SGEMM_CUDA 的 shared memory blocking](https://github.com/siboehm/SGEMM_CUDA/blob/5a7dcc513d951ba764d51bc9d587b3163f3a894d/src/kernels/3_kernel_shared_mem_blocking.cuh)。追踪 As、Bs 的装载、第一道 `__syncthreads()`、点积和第二道同步。本课 [sgemm_tiled.cuh](examples/sgemm_tiled.cuh) 给出二维线程布局，单独处理 M、N、K 越界并保留所有参与者。

## 5. Project Practice

[CPU 模型](examples/tile_model.py) 模拟分块装载、零填充及分块输出。[CUDA 程序](examples/sgemm_tiling.cu) 复用 Day 15 的参考校验与计时，比较 naive、tile 8、tile 16。需要 NVIDIA GPU 和 nvcc C++17，可使用 [Colab Notebook](experiments/day16_colab.ipynb)。

```bash
python -B 04-Kernel-Optimization/Day16/examples/tile_model.py
python -B -m unittest discover -s 04-Kernel-Optimization/Day16/tests -v
mkdir -p build/day16
nvcc -O3 -std=c++17 -lineinfo 04-Kernel-Optimization/Day16/examples/sgemm_tiling.cu -o build/day16/sgemm_tiling
./build/day16/sgemm_tiling --check
./build/day16/sgemm_tiling > build/day16/sgemm-tiling.csv
```

## 6. Experimental Research

固定数据、参考校验和计时，看 tile 从 8 增到 16 时，global load 请求量、理论 shared memory 占用和设备耗时如何变化。[实验报告](experiment_report.md) 给出字段、预热和计量口径。

## 7. Research Extension

更大的 tile 能增加每次装载的复用次数，同时需要更多线程和 shared memory。选择尺寸前可估算每个 block 资源，下一步再让多个输出共享同一线程的寄存器操作数。

## 8. Assessment

验收条件为三项 CPU 测试全部通过，八题至少答对六题，并能画出两道 barrier 的生产者和消费者。

1. T=16 的每 block 有多少线程？
2. M=17、N=23，16×16 输出 tile 共几个？
3. K=19 时每个 block 执行几轮？
4. 加载前依据哪两个轴检查 A 的边界？
5. 越界输出线程是否可以在第一次 barrier 前 return？
6. 第二次 barrier 防止什么？
7. T=8 时两个共享数组合计多少字节？
8. 源代码少读 16 倍是否能直接推出 DRAM 降低 16 倍？

<details>
<summary>参考答案</summary>

1. 256。
2. 四个。
3. 两轮。
4. A 的 row 和 K。
5. 它仍需要参加 barrier，也可能依然需要共同加载某些输入。
6. 防止下一轮覆盖其他线程仍在读取的 tile。
7. 2×8²×4=512。
8. 需要另外确认 cache、合并、事务和活动线程数。

</details>

继续完成 [研究题](research_questions.md)，核对 [参考资料](references.md)。
