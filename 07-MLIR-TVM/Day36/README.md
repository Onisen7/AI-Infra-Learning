# Day 36 · MLIR Toy · 先保留张量形状

`[[1,2,3],[4,5,6]]` 和 `[[1,2],[3,4],[5,6]]` 按行展开后都是 `1,2,3,4,5,6`。如果只看展开后的数字，你还能看出原来有几行吗？今天用 Toy 的张量字面量看编译器如何保留这条信息。

## 1. Knowledge Framework

能手算 rank（维数）和 shape（每一维的长度），能从 AST 读取形状信息，并能指出不规则行在何时被拒绝。沿用 [Day 35 的源码到 AST](../../06-LLVM-Compiler/Day35/README.md) 作为前置。

### 学习时间安排

| 环节 | 时间 | 产出 |
|---|---:|---|
| 手画两个张量 | 60 分钟 | 比较相同展平数据的两种形状 |
| 形状、维数和布局 | 75 分钟 | 写出第二行起点 |
| 阅读 Toy 源码 | 55 分钟 | 找到张量字面量里的形状 |
| 本地代码实操 | 105 分钟 | 验证规则矩形和错误输入 |
| 分析边界 | 70 分钟 | 解释不规则行的诊断位置 |
| 自测 | 40 分钟 | 从新输入独立推导形状 |

必做 405 分钟。选做 35 分钟，扩展到秩为 3 的规则张量。

## 2. Fundamentals

```text
A: shape=(2,3)      B: shape=(3,2)
[1 2 3]             [1 2]
[4 5 6]             [3 4]
                    [5 6]
```

两个张量的 rank 都是 2，元素个数都是 6。A 的 `[1,0]` 是 4，B 的 `[1,0]` 是 3。行主序（row-major）依行编号排列，第二行的起点取决于每行宽度。编译器在 AST 中保留成行的数据和形状，后续就能检查两个操作数是否匹配、生成正确的索引，并在降到低层之前知道形状。

## 3. Prerequisites

回看 [二维行主序](../../knowledge-base/cpp/row-major-layout.md)。本课用 JSON 数组承载张量输入，并用标准库读取。示例接受非空矩形和可以精确转换为 f32 的小整数。

## 4. Source Code Analysis

在 [MLIR Toy 第 1 章](https://mlir.llvm.org/docs/Tutorials/Toy/Ch-1/) 找 `LiteralExprAST`，观察字面量的数据和维度如何同在一个表达式里。对照 [tensor_literal.py](examples/tensor_literal.py) 中的 `rows` 与派生的 `shape`。代码在读完一行后核对列数，便于指出出问题的是哪一行。

## 5. Project Practice

第一条打印形状 (2,3) 与六个值。第二条输出第 1 行（从 0 开始）的列数错误。可以从 [CPU Notebook](experiments/day36_colab.ipynb) 运行同一示例。

```bash
python -B 07-MLIR-TVM/Day36/examples/tensor_literal.py '[[1,2,3],[4,5,6]]'
python -B 07-MLIR-TVM/Day36/examples/tensor_literal.py '[[1,2],[3]]'
python -B -m unittest discover -s 07-MLIR-TVM/Day36/tests -v
```

若不理解两个结果的区别，先在纸上画第二行，给第一项标下标，再分别找它在展平数据中的位置。

## 6. Experimental Research

固定展平后的 1 到 6，只改变行数与每行列数。核对 `[1,0]` 和末项的位置，再测试列数不匹配时诊断是否准确。 [实验报告](experiment_report.md)

## 7. Research Extension

下一课把形状写进 MLIR 的 `tensor<2x3xf32>`。随后用结构化的 tensor 运算表达逐元素加或转置，等到需要时再生成循环与地址。

## 8. Assessment

验收条件为三项测试通过，八题独立答对六题，并能区分相同展平数据的两个形状。先写理由，再展开答案。

1. (2,3) 的 rank 是多少？
2. 元素总数？
3. 按行展开时 (2,3) 第二行的起点偏移是多少？
4. (3,2) 的同一偏移？
5. `[[1,2],[3]]` 可以按 (2,2) 读取吗？
6. 为何用不可变元组保存行？
7. 展平后怎样区分 2×3 和 3×2？
8. 为什么限制整数的范围？

<details>
<summary>参考答案</summary>

1. 2。
2. 6。
3. 3 个元素。
4. 2 个元素。
5. 第二行缺一项，示例明确拒绝。
6. 构造后行长和数据不再局部改变，shape 可以从它稳定推导。
7. 需要保留 shape 或其他等价的维度信息。
8. 使所接受整数都能精确转换成后续的 f32 常量。

</details>

[研究题](research_questions.md) · [上游资料](references.md)
