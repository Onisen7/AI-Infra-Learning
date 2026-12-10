# Day 31 · AST 求值 · 从树上算出第一个结果

昨天得到的树 `(+ 2 (* 3 4))` 还没有执行。今天让解释器走一遍树，得到 14。这个小解释器会作为以后检验编译结果的参考。

## 1. Knowledge Framework

能按子节点到父节点的顺序手算结果，能用一个字典给名字赋值，能解释 64 位结果溢出时为什么可能变成负数。先补齐 [Day 30 的括号和左结合](../Day30/README.md) 两个练习。

### 学习时间安排

| 环节 | 时间 | 产出 |
|---|---:|---|
| 手工求值 | 65 分钟 | 给树上每个算术节点标值 |
| 名字和宽度 | 70 分钟 | 解释查找与 64 位边界 |
| 源码观察 | 45 分钟 | 追踪 NamedValues |
| 修改和对拍 | 105 分钟 | 覆盖缺名字与溢出 |
| 实验 | 75 分钟 | 记录同一 AST 的两种绑定 |
| 自测 | 40 分钟 | 换一个输入手算 |

必做 400 分钟。选做 40 分钟，对比任意精度整数与固定宽度整数。

## 2. Fundamentals

每个节点都返回一个值。数字本身就有值。名字要查表。二元节点先得到左右两值，再计算结果。

```text
3 * 4 → 12
2 + 12 → 14
```

将 3 换成名字 `x`。解析得到同一棵树，只在求值时查 `x`：当 `x=3`，结果是 14。当 `x=-3`，结果是 -10。输入绑定缺名字时明确报错。

从今天起，算术采用有符号 64 位的回绕语义。用 4 位作纸笔缩小版：`0111` 表示 7，加 1 得到 `1000`，按有符号解释是 -8。程序先保留低 64 位，再用符号位解释。同样的语义用于下一课的 LLVM 指令，以便独立对拍。

## 3. Prerequisites

了解 [AST 的树形分组](../Day30/README.md) 与 [位宽基础](../../knowledge-base/cpp/bitwise-operations.md)。本课使用 Python 3.10 或更高版本及标准库。字典键保存名字，值由 `--bind` 传入。

## 4. Source Code Analysis

[LLVM Kaleidoscope 第 3 章](https://llvm.org/docs/tutorial/MyFirstLanguageFrontend/LangImpl03.html) 的 `VariableExprAST::codegen` 在 `NamedValues` 里寻找变量。本课 [evaluator.py](examples/evaluator.py) 的 `evaluate` 用同样的查表思路取得整数，并直接计算。上游代码生成器返回 LLVM 值，本课解释器返回 Python 中表示有符号 64 位的整数。

## 5. Project Practice

先用纸笔算出 14 和 -10，再运行命令。第三条省略 x 的绑定，应报告 `unbound name: x`。也可运行 [CPU Notebook](experiments/day31_colab.ipynb)。

```bash
python -B 06-LLVM-Compiler/Day31/examples/evaluator.py "2 + 3 * 4"
python -B 06-LLVM-Compiler/Day31/examples/evaluator.py --bind x=-3 "2 + x * 4"
python -B 06-LLVM-Compiler/Day31/examples/evaluator.py "2 + x * 4"
python -B -m unittest discover -s 06-LLVM-Compiler/Day31/tests -v
```

如果期望 -10 却得到 20，先确认 AST 外层是加法。树正确时再查看绑定和左右子节点的返回值。

## 6. Experimental Research

固定表达式 2+x*4，改变 x 的绑定。单独比较普通加法与有符号最大值加一。记录测试环境和精确整数结果。 [实验报告](experiment_report.md)

## 7. Research Extension

后续两种方法会产生可观察的结果：遍历 AST 求值，以及将 AST 生成为 LLVM IR 后执行。保留今天的解释器，避免用编译器自身当作参考。

## 8. Assessment

验收条件为四项测试通过，八题答对六题，并能手算一个需要绑定和回绕的算例。先写理由，再展开答案。

1. 求值 `(+ 2 (* 3 4))` 时先得到哪个中间数？
2. 同一个树能使用不同 x 值吗？
3. x 不在字典会怎样？
4. 4 位的 0111 加 1 得到什么？
5. 保留低 64 位在代码中怎样表达？
6. 为什么 2^64 的低 64 位为零？
7. 有了 AST 能跳过变量绑定吗？
8. 为什么要保留独立参考？

<details>
<summary>参考答案</summary>

1. 先得到 12。
2. 可以，改变求值时的绑定。
3. 明确报 unbound name。
4. 低四位为 1000，按有符号解释为 -8。
5. 用对 2 的 64 次方取模。
6. 唯一置位的是第 65 位，保留低位后全为零。
7. 名字节点仍需要查表。
8. 它能用较短的不同实现对拍后续编译执行结果。

</details>

[研究题](research_questions.md) · [上游资料](references.md)
