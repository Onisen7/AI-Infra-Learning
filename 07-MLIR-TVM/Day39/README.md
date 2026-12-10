# Day 39 · MLIR 降层 · 从一条张量加法看到双层循环

Day 38 说 `result[i,j] = A[i,j] + bias[j]`。如果要让机器逐个读取、相加、写回，哪些循环和索引需要出现？今天运行真正的 MLIR 转换，逐层看它把这些细节展开。

## 1. Knowledge Framework

能区分 lowering（降层）、bufferization（缓冲区化）和 loop conversion（转成循环），能在 IR 里找到行列边界和偏置读取。先复习 [Day 38](../Day38/README.md) 的行广播。

### 学习时间安排

| 环节 | 时间 | 产出 |
|---|---:|---|
| 先写纸笔双循环 | 60 分钟 | 标出 A 和 bias 的索引 |
| 读四种 IR 形态 | 80 分钟 | 圈出 tensor、memref 和 scf |
| 对照官方 pass | 45 分钟 | 定位三个转换各处理什么 |
| 运行真实工具 | 105 分钟 | 保留四份输出逐次比较 |
| 验证与分析 | 75 分钟 | 核对另一个矩形和错轴 |
| 自测 | 40 分钟 | 判断输出是否复用输入缓冲区 |

必做 405 分钟。选做 35 分钟，分析融合前后的中间缓冲区。

## 2. Fundamentals

```text
想要的结果          每个 (i,j) 得到 A[i,j] + bias[j]
张量 IR             linalg.broadcast → arith.addf
结构化算子          linalg.broadcast → linalg.generic
缓冲区化            形状还在，参数与结果使用 memref
循环 IR             scf.for → memref.load → addf → memref.store
```

用 2×3 样例看循环。外层从 0 到 2（不含 2），内层从 0 到 3（不含 3）。第一次读偏置只用内层 j。当前流水线把偏置先展开到临时缓冲区，再执行另一组循环相加。实际输出还把结果写入矩阵输入缓冲区并返回它。复用省空间，但调用边界需要明确哪块缓冲区允许修改。

## 3. Prerequisites

回看 [Day 37 的 tensor 类型](../Day37/README.md)、[Day 38 的广播轴](../Day38/README.md)。张量是值。`memref` 包含可寻址的缓冲区描述，允许通过索引读写。`scf.for` 用上界和步长表达迭代。

## 4. Source Code Analysis

查看 [MLIR Passes](https://mlir.llvm.org/docs/Passes/) 的 convert-elementwise-to-linalg、convert-linalg-to-loops，再读 [Bufferization](https://mlir.llvm.org/docs/Bufferization/)。[lower_linalg.py](examples/lower_linalg.py) 调用 IREE 包中的 iree-opt，只改变 pass 流水线，不改变输入形状。

## 5. Project Practice

用 Day 37 的 IREE 3.14.0 环境。依次运行下面四个命令。打开 [CPU Notebook](experiments/day39_colab.ipynb) 前也需要同一依赖。

```bash
python -B 07-MLIR-TVM/Day39/examples/lower_linalg.py --stage source
python -B 07-MLIR-TVM/Day39/examples/lower_linalg.py --stage linalg
python -B 07-MLIR-TVM/Day39/examples/lower_linalg.py --stage buffers
python -B 07-MLIR-TVM/Day39/examples/lower_linalg.py --stage loops
python -B -m unittest discover -s 07-MLIR-TVM/Day39/tests -v
```

第一次读 loops 输出，只找第一组循环中 `memref.load` 的来源和 `memref.store` 的目的地。第二次再看加法的标量操作数。

## 6. Experimental Research

先让 2×3 通过每个阶段，再只改变为 3×5，比较有哪些边界和类型随之改变。保留完整输出，确认输入错轴时工具退出。 [实验报告](experiment_report.md)

## 7. Research Extension

后续若将广播与相加融合，可以考虑直接使用 `bias[j]`，避免整块展开。先用下一课的本机执行对拍建立基线，再测变化。

## 8. Assessment

验收条件为三项真实转换测试通过、八题答对至少六题，并能从最终 IR 找出偏置下标与实际写回目标。先写理由，再展开答案。

1. 哪一步把 arith.addf 的逐元素张量操作变为 linalg 结构？
2. 何时张量参数变成 memref？
3. scf.for 的 0 到 3 有哪三个索引？
4. 偏置加载为何只需要一个索引？
5. 此例广播结果会不会先写临时缓冲区？
6. 怎样确认结果是否复用输入缓冲区？
7. 为什么在两个不同形状都验证？
8. 结构检查能替代 CPU 数值执行吗？

<details>
<summary>参考答案</summary>

1. convert-elementwise-to-linalg。
2. one-shot-bufferize。
3. 0、1、2。
4. 它只有列轴。
5. 会，观察第一组循环的 memref.store。
6. 观察末尾的返回值和加法写入目标。
7. 能发现硬编码循环边界。
8. 本课检查转换结构，后续另行验证执行值。

</details>

[研究题](research_questions.md) · [上游资料](references.md)
