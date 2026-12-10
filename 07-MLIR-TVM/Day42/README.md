# Day 42 · Mini Tensor Compiler · 给广播加法接一个 ReLU

对 `[-3, 1, 2]` 加偏置 `[1, -2, 3]` 得到 `[-2,-1,5]`。再把负数截成零，得到 `[0,0,5]`。今天把这两步连起来，让前端先检查形状，再编译执行这个小张量图。

## 1. Knowledge Framework

能从形状追踪到 MLIR 与本机执行，能说明如何验证一个新算子。先完成 [Day 40 的实际执行](../Day40/README.md) 和 [Day 41 的尾块](../Day41/README.md)。

### 学习时间安排

| 环节 | 时间 | 产出 |
|---|---:|---|
| 手算两个节点 | 60 分钟 | 写出中间矩阵和结果 |
| 画图与核对类型 | 75 分钟 | 标注每条边的形状 |
| 读上游定义 | 45 分钟 | 核对 maximumf |
| 端到端执行 | 105 分钟 | 对比两个模式与两种形状 |
| 验收实验 | 80 分钟 | 复用数值参考与调度报告 |
| 自测 | 40 分钟 | 定位一个故障 |

必做 405 分钟。选做 45 分钟，核对两种形状的 TVM 候选排名。

## 2. Fundamentals

```text
bias[列] → broadcast → bias[行,列]
                           ↓
A[行,列] ──────────────→ addf → 可选 maximumf(值,0) → 输出
```

偏置宽度要与 A 的列数一致。加法和 ReLU 保持矩形不变。前端根据用户选的模式生成一条或两条运算。实际 LLVM/MLIR 验证检查组成的图是否合规。CPU 执行后用 NumPy 独立参考核对。

## 3. Prerequisites

回看 [广播维度](../Day38/README.md) 和 [MLIR 降层](../Day39/README.md)。ReLU 对此处有限输入的定义是 `max(x,0)`。今天只接收 f32 矩阵及每列一个偏置。

## 4. Source Code Analysis

[MLIR arith.maximumf](https://mlir.llvm.org/docs/Dialects/ArithOps/#arithmaximumf-arithmaximumfop) 定义逐元素最大值。阅读 [tensor_compiler.py](examples/tensor_compiler.py) 的 `compile_graph` 与 `run_graph`，找出形状检查、IR 验证和对拍三处。

## 5. Project Practice

使用 [Day 40 的 IREE 环境](../Day40/README.md#5-project-practice)。默认第一行输出 `[0,0,5]`。选择 identity 时，该行输出 `[-2,-1,5]`。也可用 [CPU Notebook](experiments/day42_colab.ipynb)。

```bash
python -B 07-MLIR-TVM/Day42/examples/tensor_compiler.py
python -B 07-MLIR-TVM/Day42/examples/tensor_compiler.py --activation identity
python -B -m unittest discover -s 07-MLIR-TVM/Day42/tests -v
```

复盘调度时回到 [Day 41 的候选实验](../Day41/README.md#5-project-practice)，它对单独的偏置加法比较分块。

## 6. Experimental Research

固定输入，对比 identity 和 ReLU 的输出与生成的操作。随后换成 3×1，检查同一个偏置是否被三行共用。 [实验报告](experiment_report.md)

## 7. Research Extension

加法结果只有一个 ReLU 消费者时，可以研究融合能否省掉中间物化。在判断性能前，先对拍原版和融合版语义。

## 8. Assessment

验收条件为三项 CPU 测试通过，八题至少答对六题，能独立画图并让两种模式得到正确结果。先写理由，再展开答案。

1. 偏置长度要和哪一维相等？
2. ReLU(-2) 是多少？
3. ReLU 会改变矩阵形状吗？
4. LLVM/MLIR 如何检查生成结构？
5. 数值参考是什么？
6. 为什么要测负值？
7. TVM 切分改变算式吗？
8. 两种运算一定会物化两次吗？

<details>
<summary>参考答案</summary>

1. 矩阵列数。
2. 0。
3. 保持形状。
4. 调用 verifier。
5. NumPy 的 f32 加法和 maximum。
6. 它能检验激活是否执行。
7. 改变迭代分组，算术公式保持。
8. 需查看实际后端和优化输出。

</details>

[研究题](research_questions.md) · [上游资料](references.md)
