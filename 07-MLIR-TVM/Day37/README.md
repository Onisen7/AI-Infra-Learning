# Day 37 · MLIR Dialect · 把 2×3 加法写成一条张量操作

取两个 2×3 矩阵。在 Python 里，你可以用两层循环逐项相加。今天先让 IR 用一条操作表达整件事，并把形状原样写在操作旁边。

## 1. Knowledge Framework

能解释 dialect（方言）怎样为一组操作命名并定义规则，能在文本中认出函数、常量和加法，能通过真实 MLIR 验证。先会从 [Day 36](../Day36/README.md) 算 2×3 的形状。

### 学习时间安排

| 环节 | 时间 | 产出 |
|---|---:|---|
| 手算矩阵相加 | 60 分钟 | 预测输出和形状 |
| 读 MLIR 文本 | 75 分钟 | 圈出 dialect、值与类型 |
| 上游源码 | 50 分钟 | 定位 Toy 的高层操作 |
| 生成与验证 | 105 分钟 | 在真实 MLIR 上检查模块 |
| 错例实验 | 75 分钟 | 比较同元素数的不同形状 |
| 自测 | 40 分钟 | 用新输入手写类型 |

必做 405 分钟。选做 40 分钟，将小矩阵加法扩展为两条依赖操作。

## 2. Fundamentals

看 `%sum = arith.addf %a, %b : tensor<2x3xf32>`。左侧是结果名，右侧 `arith.addf` 是 arith 方言的浮点加法。操作两侧的值有相同张量类型，所以其含义是同一坐标的两项相加。类型里的 `2x3` 是两维长度，`f32` 是每项的元素类型。

```text
输入 A、B       两个 tensor<2x3xf32>
arith.addf      仍得到 tensor<2x3xf32>
func.return     函数交还整个张量
```

`func` 描述函数和返回，`arith` 描述数学操作。将它们写在同一个模块里，读代码的人可以先看张量数据流，等需要时再看循环。

## 3. Prerequisites

理解 [shape 和行主序](../Day36/README.md) 与 [SSA 值](../../06-LLVM-Compiler/Day32/README.md)。命名的 `%a`、`%b` 和 `%sum` 都是值，`dense` 常量里有实际数据。

## 4. Source Code Analysis

[MLIR Toy 第 2 章](https://mlir.llvm.org/docs/Tutorials/Toy/Ch-2/) 展示怎样从 AST 生成带方言的操作。[tensor_add_ir.py](examples/tensor_add_ir.py) 选择标准的 arith 和 func，先用 Python 比较形状，再生成真实 MLIR。对照 `emit_add` 中函数返回类型和每条指令的类型位置。

## 5. Project Practice

把第一个位置的输出先手算一遍，再查看生成的 `dense` 和 `arith.addf`。只生成文本时使用 Python 标准库。实际验证安装 IREE 打包的 MLIR 绑定，也可先用 [CPU Notebook](experiments/day37_colab.ipynb)。

```bash
python -m pip install iree-base-compiler==3.14.0
python -B 07-MLIR-TVM/Day37/examples/tensor_add_ir.py --verify '[[1,2,3],[4,5,6]]' '[[10,20,30],[40,50,60]]'
python -B -m unittest discover -s 07-MLIR-TVM/Day37/tests -v
```

把第二个输入改成 3×2，可以看到相同元素数仍不符合形状要求。

## 6. Experimental Research

固定元素为 f32，比较 2×3、2×1 的同形状加法，以及元素个数相同而形状不同的输入。手动写错返回值类型时，另外记录真实 MLIR 报错。 [实验报告](experiment_report.md)

## 7. Research Extension

下一课检查 broadcast（广播）需要哪些形状条件，并比较前端主动报错和 MLIR verifier 报错的责任边界。

## 8. Assessment

验收条件为三项测试通过，八题独立答对六题，能从操作名和类型解释一个 2×3 加法。先写理由，再展开答案。

1. `arith` 是什么？
2. `func.func` 表达什么？
3. `tensor<2x3xf32>` 的 rank？
4. 该张量有多少项？
5. 同元素数就满足这条加法的类型规则吗？
6. `%sum` 指什么？
7. `dense` 保存什么？
8. 验证阶段会打印矩阵数值吗？

<details>
<summary>参考答案</summary>

1. 定义算术操作的一组规则，即 dialect。
2. 函数。
3. 2。
4. 6。
5. 两个操作数需要匹配的形状和元素类型。
6. 加法产生的 SSA 值。
7. 实际张量常量数据。
8. 本实验验证模块结构，数值执行在后续练习。

</details>

[研究题](research_questions.md) · [上游资料](references.md)
