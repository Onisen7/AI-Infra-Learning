# Day 23 · Triton 二维 stride 与矩形布局

为二维逐元素加实现每个张量自己的 stride，验证 contiguous、转置视图与带 padding 的视图。当前 **GPU validation pending**。

## 1. Knowledge Framework

掌握 shape、stride、storage offset 和二维 tile。能在 2D program grid 中用广播构造索引，计算转置地址并保护输出的无效区间。

### 学习时间安排

| 环节 | 时间 | 产出 |
|---|---:|---|
| 视图与张量布局 | 75 分钟 | 手推三种输入布局 |
| 二维广播与 mask | 75 分钟 | 写出指针矩阵 |
| 源码追踪 | 50 分钟 | 解释 stride 与布局 |
| 模型和 GPU 对拍 | 95 分钟 | 验证矩形及 padding |
| 性能实验 | 75 分钟 | 对照三种输入布局 |
| 验收 | 35 分钟 | 完成八题和研究设计 |

必做 405 分钟（6 小时 45 分钟）。选做 40 分钟，用两个 tile 方向做对照。

## 2. Fundamentals

同一个逻辑坐标 (row,col) 在张量中的元素偏移为 row×stride_row + col×stride_col。以张量指针为基址时，视图的 storage offset 已含在指针里。对于 2×3 矩阵，contiguous stride=(3,1)。转置一个物理 3×2 连续张量得到同形状视图，stride=(1,2)。维度相同仍可有不同物理地址。

```text
逻辑坐标      (0,0) (0,1) (0,2) (1,0) (1,1) (1,2)
连续偏移         0     1     2     3     4     5
转置视图偏移      0     2     4     1     3     5
```

Triton 用 row[:,None] 和 col[None,:] 广播形成二维 offsets，同时要求 `row < M` 和 `col < N`。为输入 X、Y、输出各自合成地址。

## 3. Prerequisites

复习 [Day 22 的 Program ID 和 mask](../Day22/README.md)、[Day 10 的 CUDA 行 stride](../../02-CUDA-Basics/Day10/README.md)。区分保存 tensor 值的 storage 和描述视图的 shape/stride。如果调用 `contiguous()` 改变布局，转换开销需要单独记录。

## 4. Source Code Analysis

阅读 [Triton-Puzzles Puzzle 3](https://github.com/gpu-mode/Triton-Puzzles/blob/4d794abed02292081500ebf4b1e35cd5fc5fb019/Triton-Puzzles.ipynb) 的二维广播，以及 [Triton GEMM 教程](https://triton-lang.org/main/getting-started/tutorials/03-matrix-multiplication.html) 的 Pointer Arithmetic。跟踪本课 [strided_add.py](examples/strided_add.py) 的 `add_2d`，区分视图首地址、独立步长与二维边界。

## 5. Project Practice

运行 [CPU 模型](examples/stride_model.py) 检查转置输入与有偏移的 padding。CUDA 上用同维度和同数值比较三种 X 布局，Y 连续，输出固定使用有左/右 padding 的视图，并验证底部 guard。使用 [Day 22 的环境](../Day22/README.md#5-project-practice) 或 [Colab](experiments/day23_colab.ipynb)。

```bash
python -B 05-Triton/Day23/examples/stride_model.py
python -B -m unittest discover -s 05-Triton/Day23/tests -v
mkdir -p build/day23
python -B 05-Triton/Day23/examples/strided_add.py --check
python -B 05-Triton/Day23/examples/strided_add.py > build/day23/layout.csv
```

## 6. Experimental Research

固定 tile=8×32，并保持 Y、输出布局、逻辑输入值和运算相同，只改变 X 的视图。 [实验报告](experiment_report.md) 给出变量与边界。若要评价布局转换加算子整体成本，另测一次端到端路径。

## 7. Research Extension

选择两种 tile 方向，让逻辑邻居映射适应不同 stride。进一步用 profiler 阐明改变 X 地址后合并访问是否减弱。若输入来自更长算子链，要同时衡量输出布局供下游使用的成本。

## 8. Assessment

验收条件为三个 CPU 测试通过、至少六题答对，并能手算有偏移输出的有效物理地址。

1. 2×3 连续矩阵的 row/col stride 分别是多少？
2. 3×2 连续矩阵转置为 2×3 后呢？
3. 为什么 kernel 不将 Python 的 storage offset 再加一次？
4. 怎样用广播组合二维行列索引？
5. 边界 mask 为什么需包含两轴？
6. 输出的 stride 必须与输入 X 一致吗？
7. 比较三种布局时哪几项保持固定？
8. 单独测 kernel 是否覆盖 `contiguous()`？

<details>
<summary>参考答案</summary>

1. (3,1)。
2. (1,2)。
3. 传进 kernel 的张量地址已经是当前视图的首地址。
4. row[:,None] 与 col[None,:] 按各自 stride 广播相加。
5. M 和 N 均可能出现最后一个不满的 tile。
6. 独立计算输出偏移和 mask，因此可采用不同 stride。
7. 逻辑 shape、值、Y 与输出布局、tile、设备和测量条件。
8. 本实验的转换在计算计时外，端到端需另测。

</details>

用 [研究题](research_questions.md) 和 [参考资料](references.md) 补齐对照条件。
