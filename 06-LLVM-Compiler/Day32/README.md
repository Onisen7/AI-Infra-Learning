# Day 32 · LLVM IR · 把一棵树写成三条指令

前面两课把 `2 + 3 * 4` 变成树并算出 14。今天把这棵树翻译成 LLVM 能检查的指令。先试着给 `3 * 4` 的结果起一个临时名字。

## 1. Knowledge Framework

你能从 AST 写出乘、加和返回三条 IR，找出哪个定义先被哪个指令使用，并能运行 LLVM verifier（验证器）。先确认能用 [Day 31 的参考解释器](../Day31/README.md) 得到 14。

### 学习时间安排

| 环节 | 时间 | 产出 |
|---|---:|---|
| 手写三个 IR 指令 | 60 分钟 | 用临时值连接两个运算 |
| SSA 与类型 | 75 分钟 | 标出定义、使用和位宽 |
| LLVM 教程 | 50 分钟 | 追踪 CreateFMul 和 CreateFAdd |
| 生成并验证 IR | 105 分钟 | 验证一个带参数的函数 |
| 边界对照 | 75 分钟 | 处理负数和超范围常量 |
| 自测 | 40 分钟 | 将一棵新树降为 IR |

必做 405 分钟。选做 40 分钟，读一遍函数定义和 entry 标签。

## 2. Fundamentals

想象你只允许每行做一件事。先做乘法，把结果叫 `%v0`。下一行把 2 与 `%v0` 相加。最后用 `ret` 交还结果。

```llvm
define i64 @calc() {
entry:
  %v0 = mul i64 3, 4
  %v1 = add i64 2, %v0
  ret i64 %v1
}
```

`i64` 表示 64 位整数值。标了类型的指令为结果留下可检查的约束。每个临时值在文本中只有一个定义，这是 SSA（静态单赋值）的一条核心规则。使用已经生成的孩子结果，才能生成父节点的指令。代码用递归顺序做到这一点。

## 3. Prerequisites

复习 [AST 节点](../Day30/README.md) 和 [有符号 64 位回绕](../Day31/README.md)。IR 中 `%` 开头的是局部值，`@` 开头的是全局函数名。课程只生成一个入口块和无额外溢出标记的整数加减乘。

## 4. Source Code Analysis

[Kaleidoscope 第 3 章](https://llvm.org/docs/tutorial/MyFirstLanguageFrontend/LangImpl03.html) 用 IRBuilder 的 `CreateFMul`、`CreateFAdd` 生成二元浮点运算，并调用 `verifyFunction`。本课 [emit_ir.py](examples/emit_ir.py) 独立生成整数 IR 文本，随后让 LLVM 的模块验证器检查。换成带名字的表达式时，在 `FunctionEmitter` 找 x 如何映射到 `%arg0`。

## 5. Project Practice

生成文本只需 Python 标准库。运行带 `--verify` 的命令时，使用 Python 3.12 和测试用依赖 llvmlite 0.49.0（可在 Python 虚拟环境中安装）。也可先用 [CPU Notebook](experiments/day32_colab.ipynb) 看文本，未安装 LLVM 绑定时会跳过一项验证测试。

```bash
python -B 06-LLVM-Compiler/Day32/examples/emit_ir.py "2 + 3 * 4"
python -m pip install llvmlite==0.49.0
python -B 06-LLVM-Compiler/Day32/examples/emit_ir.py --verify --param x "2 + x * 4"
python -B -m unittest discover -s 06-LLVM-Compiler/Day32/tests -v
```

若提示 `unknown parameter`，先核对命令里的 `--param`。若 IR 验证失败，先看返回类型和每个临时值的定义。

## 6. Experimental Research

对照手写 IR 与生成结果的依赖顺序。用实际 LLVM 验证三类模块，包括常规表达式、负号参数和 64 位边界。 [实验报告](experiment_report.md)

## 7. Research Extension

验证器可检查 IR 合法性。下一课会用一个通过验证却算错的 IR 说明为什么仍需和独立参考对拍。

## 8. Assessment

验收条件为文本测试和 LLVM 验证通过，八题答对六题，并能独立写出 `x * 4 + 2` 的值依赖。先写理由，再展开答案。

1. 为什么乘法先生成？
2. 哪一条使函数结束？
3. `%v0` 看起来像哪种值？
4. `i64` 中的 64 指什么？
5. `-x` 怎样用一条已有运算表示？
6. 参数名如何映射到实际值？
7. LLVM 验证成功能证明输出是 14 吗？
8. 为何生成器使用回绕规则？

<details>
<summary>参考答案</summary>

1. 外层加法需要它的 SSA 结果。
2. ret i64。
3. 一个 LLVM 局部 SSA 值。
4. 整数类型占 64 位。
5. sub i64 0, %arg0。
6. 查参数映射表，找到函数签名给出的 SSA 参数。
7. 下一课还要比较与独立参考的运行值。
8. 与课程解释器以及生成的不带溢出标记的等宽整数指令语义对齐。

</details>

[研究题](research_questions.md) · [上游资料](references.md)
