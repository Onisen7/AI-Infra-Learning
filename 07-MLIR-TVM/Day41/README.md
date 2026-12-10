# Day 41 · TVM Schedule · 把 5 列切成每组 4 列

沿用逐列偏置。原来按 `0、1、2、3、4` 依次计算。现在要求每组处理 4 列，第二组已经排出 4 个位置，却只有列 4 存在。先预测生成的循环如何跳过其余位置。

## 1. Knowledge Framework

能区分 compute（计算什么）和 schedule（怎样执行），能从 TensorIR 中找出 split 的两个索引与尾部谓词。先完成 [Day 40 的数值对拍](../Day40/README.md)。

### 学习时间安排

| 环节 | 时间 | 产出 |
|---|---:|---|
| 手排索引 | 65 分钟 | 给两组写出列号和有效性 |
| 计算与调度 | 75 分钟 | 标注原表达式和分块后循环 |
| 上游文档 | 45 分钟 | 查 split 的语义 |
| 编译并运行 | 105 分钟 | 对拍原版和分块版 |
| 小规模搜索 | 80 分钟 | 对照两个形状和三种候选 |
| 自测 | 35 分钟 | 预测另一种尾部 |

必做 405 分钟。选做 40 分钟，为一种不同 CPU 检验候选排序。

## 2. Fundamentals

输出仍是 `A[i,j] + bias[j]`。调度把 j 表示为 `outer*4 + inner`。列数为 5，外层两组，每组有四个位置。

| 外层 | 内层对应 j | 有效 j |
|---:|---|---|
| 0 | 0、1、2、3 | 全部 |
| 1 | 4、5、6、7 | 4 |

TVM 在生成的 TensorIR 里保留 `T.where(j<5)`，使尾部不读写越界。它和 [CUDA 末块](../../01-GPU-Architecture/Day02/README.md) 里的边界推导使用同样的索引关系。CPU 实验中的 tile 只是循环拆分，后续向量化或并行化各自还要施加调度。

## 3. Prerequisites

会使用向上取整推导尾块，会区分数组 shape 和每项算术。此处实际在 CPU 上运行，输入和输出用 TVM 的 runtime tensor。

## 4. Source Code Analysis

阅读 [TVM TensorIR Transformation](https://tvm.apache.org/docs/deep_dive/tensor_ir/tutorials/tir_transformation.html) 的 schedule 变换。对照 [tvm_tile.py](examples/tvm_tile.py)，`te.compute` 写计算公式，`Schedule.split` 只分列循环，`tvm.compile` 用 LLVM 后端生成 CPU 函数。

## 5. Project Practice

使用 Python 3.12 和带 LLVM 的 TVM 版本。本课实测 wheel 为 0.27.0.post1。shape 2×5 的输出与 NumPy 对拍。省去 `--tile` 使用 4，`--tile 0` 可查看未分块 TensorIR。也可先装依赖再运行 [CPU Notebook](experiments/day41_colab.ipynb)。

```bash
python -m pip install apache-tvm==0.27.0.post1
python -B 07-MLIR-TVM/Day41/examples/tvm_tile.py --tile 4
python -B 07-MLIR-TVM/Day41/examples/tvm_tile.py --tile 0
python -B -m unittest discover -s 07-MLIR-TVM/Day41/tests -v
mkdir -p build/day41
python -B 07-MLIR-TVM/Day41/examples/tvm_tile.py --benchmark > build/day41/tile-search.csv
```

若平台 wheel 没有 LLVM，先核对 `tvm.support.libinfo()["USE_LLVM"]`，再使用带该后端的 CPU 环境。

## 6. Experimental Research

在 32×31 和 128×129 上分别比较 tile 0、4、8，先对拍完整输出，再按 shape 用中位时间挑候选。 [实验报告](experiment_report.md)

## 7. Research Extension

分块和向量化可以组合。先证明单独进行分块时语义保持，再加上向量化并检查非整倍数尾部。

## 8. Assessment

验收条件为三项测试通过，八题独立答对六题，能用 5 列解释 T.where 以及每个有效位置。先写理由，再展开答案。

1. 哪个接口定义加法公式？
2. split 改变哪些循环？
3. 外层 1、内层 2 对应列几？
4. 它会写入 5 列矩阵吗？
5. tile 0 在示例表示什么？
6. 两个版本该怎样做公平对拍？
7. 这次搜索是否计入编译？
8. 所有 shape 能直接沿用一次胜出的 tile 吗？

<details>
<summary>参考答案</summary>

1. te.compute。
2. 将原列循环拆成外层和内层。
3. 6。
4. 谓词为假，跳过。
5. 保留原循环。
6. 固定 shape、dtype 和输入，与同一 NumPy 参考比较。
7. 编译和分配在计时外。
8. 不同形状、设备或调用成本都可能改变排名。

</details>

[研究题](research_questions.md) · [上游资料](references.md)
