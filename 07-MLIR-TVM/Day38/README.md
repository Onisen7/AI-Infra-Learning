# Day 38 · MLIR 形状约束 · 一行偏置怎样加到每一行

把 `[10,20,30]` 加到 `[[1,2,3],[4,5,6]]`。先算左下角：第二行仍使用偏置的第一项。这个操作叫 broadcast（广播），今天把它的轴明确写进 MLIR。

## 1. Knowledge Framework

你能从右侧数据和输出形状推算索引，能说明 `dimensions=[0]` 表示新增哪一维，并能从真实验证器证据判断错轴。前置为 [Day 37 的同形状加法](../Day37/README.md)。

### 学习时间安排

| 环节 | 时间 | 产出 |
|---|---:|---|
| 手算两个位置 | 60 分钟 | 写出每个位置使用哪个偏置值 |
| 读 shape 和轴 | 75 分钟 | 辨认广播扩展的维 |
| 查上游定义 | 50 分钟 | 读 linalg.broadcast 的 dimensions 参数 |
| 生成与运行验证 | 100 分钟 | 手动制造一个错轴 |
| 对照实验 | 75 分钟 | 分别比较前端和底层报错 |
| 自测 | 40 分钟 | 把规则用到 3×2 |

必做 400 分钟。选做 40 分钟，另做一个列向量广播。

## 2. Fundamentals

矩阵位置 `(row,col)` 使用偏置 `bias[col]`。偏置只有列坐标。同一列换行以后，仍取同一偏置。

```text
矩阵   [1  2  3]        偏置展开 [10 20 30]       结果 [11 22 33]
       [4  5  6]                 [10 20 30]            [14 25 36]
```

IR 中原偏置是 `tensor<3xf32>`。目标是 `tensor<2x3xf32>`，`dimensions=[0]` 表示添加第 0 维（行）。保留下来的轴是列，因此其长度还要是 3。生成同形状的张量值以后，再交给 `arith.addf`。是否需要实际保存完整展开值，取决于后续降层和优化。

## 3. Prerequisites

复习 [Day 36 的二维坐标](../Day36/README.md)。位置从 0 开始。`tensor.empty` 提供结果所需的形状，由后续广播写出值。

## 4. Source Code Analysis

[Linalg 方言的 broadcast 说明](https://mlir.llvm.org/docs/Dialects/Linalg/#linalgbroadcast-linalgbroadcastop) 定义 `dimensions` 对输出轴的约束。阅读 [broadcast_lab.py](examples/broadcast_lab.py) 的两条路径。参考函数按列访问偏置，编译路径给输入向量、目标张量和轴写入显式类型。

## 5. Project Practice

使用 Day 37 的 IREE 编译绑定环境。第一条应打印上面的两行参考值，第二条因偏置长度错误退出。也可用 [CPU Notebook](experiments/day38_colab.ipynb)。

```bash
python -B 07-MLIR-TVM/Day38/examples/broadcast_lab.py --verify '[[1,2,3],[4,5,6]]' '[10,20,30]'
python -B 07-MLIR-TVM/Day38/examples/broadcast_lab.py '[[1,2,3],[4,5,6]]' '[10,20]'
python -B -m unittest discover -s 07-MLIR-TVM/Day38/tests -v
```

改成 `dimensions=[1]` 时，先问保留下来的偏置轴现在与输出的哪一维对齐，再看测试里的验证结果。

## 6. Experimental Research

先比较有效行广播与偏置宽度不匹配，再在有效模块中只改广播轴，保存 LLVM 项目的 MLIR verifier 错误信息。 [实验报告](experiment_report.md)

## 7. Research Extension

同一偏置被多行使用。后续降成循环时，可以让每次迭代直接读取 `bias[col]`，也可以先生成中间张量。比较两种数据流是否留下物化开销。

## 8. Assessment

验收条件为三项测试通过，八题至少正确六题，并能对新矩阵指出扩张轴、保留轴和实际偏置索引。先写理由，再展开答案。

1. 偏置索引用 row 还是 col？
2. 第二行第一项结果是多少？
3. `dimensions=[0]` 新增哪一维？
4. 广播逻辑结果的形状是什么？
5. 为何宽度为 2 的偏置失败？
6. 改成 dimensions=[1] 要留住哪一轴？
7. 输出是否需要提前填 0？
8. 可否推断整个展开张量一定被写入内存？

<details>
<summary>参考答案</summary>

1. col。
2. 4+10=14。
3. 输出的行轴。
4. 2×3。
5. 保留的列轴长度必须是 3。
6. 行轴，此例长度为 2。
7. 此示例的广播负责写出所有元素。
8. 需要查看具体优化与 lowering 的结果。

</details>

[研究题](research_questions.md) · [上游资料](references.md)
