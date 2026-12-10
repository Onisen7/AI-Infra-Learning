# Day 34 · LLVM 控制流 · 两条路汇合时 `phi` 选哪个值

想定义一条规则：负数取相反数再加 2，其他数直接加 1。给 `x=-3` 和 `x=0` 分别算一遍。今天要让 LLVM 表达「只走其中一条路，最后用走过的那条路算出的值」。

## 1. Knowledge Framework

你能从条件追踪执行路径，能读懂基本块标签、分支和 phi 的两项输入，并能验证两条路径和零边界。先确认 [Day 33 的 CPU 执行练习](../Day33/README.md) 已运行。

### 学习时间安排

| 环节 | 时间 | 产出 |
|---|---:|---|
| 用纸笔走两条路 | 60 分钟 | 写出负数与零的执行路径 |
| 读 CFG、br 与 phi | 75 分钟 | 标出四个基本块和连边 |
| 上游源码 | 50 分钟 | 跟踪 CreatePHI 与 addIncoming |
| 运行和改错 | 105 分钟 | 验证两个分支并构造坏 phi |
| 边界实验 | 75 分钟 | 比较两种极值的行为 |
| 自测 | 40 分钟 | 从标签预测实际返回值 |

必做 405 分钟。选做 40 分钟，分析两个条件嵌套时的前驱。

## 2. Fundamentals

Basic block（基本块）是一段顺序指令，最后由分支或返回决定下一步。控制流图（CFG）把基本块画成节点，把可能的跳转画成箭头。

```text
               entry: x < 0 ?
            是 /             \ 否
 negative: r0 = 2-x         other: r1 = x+1
              \               /
                join: phi → ret
```

当 x=-3，`entry` 走 `negative`，计算出 `%r0=5`。进入 `join` 后，phi 看到实际前驱是 `negative`，所以使用那一路的值 5。x=0 时走 `other`，返回 1。读 phi 的每组方括号时，先认右边的来源块标签，再找这个来源提供的左边值。

## 3. Prerequisites

先看 [Day 32 的单块 SSA](../Day32/README.md)。`icmp slt` 表示有符号小于，产生 `i1` 条件。`br` 根据条件去两个标签之一。compare、branch、join 都用 LLVM 现成指令表达。

## 4. Source Code Analysis

[Kaleidoscope 第 5 章](https://llvm.org/docs/tutorial/MyFirstLanguageFrontend/LangImpl05.html) 用 `CreatePHI` 在合并块建值，再用 `addIncoming` 写值和前驱。本课 [branch_lab.py](examples/branch_lab.py) 提供四块文本 IR，让你把两项输入与 CFG 中进入 join 的两条边连起来。

## 5. Project Practice

使用 [Day 33](../Day33/README.md#5-project-practice) 的 llvmlite 0.49.0 环境。默认输入 -3、0、5，结果分别是 5、1、6。也可用 [CPU Notebook](experiments/day34_colab.ipynb)。

```bash
python -B 06-LLVM-Compiler/Day34/examples/branch_lab.py
python -B 06-LLVM-Compiler/Day34/examples/branch_lab.py -1 0 1
python -B -m unittest discover -s 06-LLVM-Compiler/Day34/tests -v
```

读到错误的返回值时，先找条件采用 signed 还是 unsigned 比较。若 verifier 报 phi 不完整，先数有几个块可以进入 join。

## 6. Experimental Research

对拍负数、零、正数和两端极值，再删去一条 phi 输入，观察 LLVM 能否拒绝缺少前驱的模块。 [实验报告](experiment_report.md)

## 7. Research Extension

当一个分支里面还有一层条件时，真正跳向外层 join 的块可能是内层的汇合块。按 CFG 的实际连边取前驱。下一课会把条件表达式放进自己的迷你编译器。

## 8. Assessment

验收条件为三项测试通过，八题至少答对六题，能从输入独立指出实际前驱与结果。先写理由，再展开答案。

1. `icmp slt i64 -1, 0` 产生什么？
2. x=0 会进入哪个分支？
3. `br` 的作用是什么？
4. phi 对应几组输入？
5. x=-3 时 phi 返回哪一项？
6. 为什么 phi 的标签写前驱？
7. 删掉 other 输入会怎样？
8. 最小负数为何仍需单测？

<details>
<summary>参考答案</summary>

1. 真，i1 的 1。
2. other。
3. 根据条件或给定标签转移控制流。
4. 当前 join 有两个前驱，需要两组。
5. 来自 negative 的 r0，数值 5。
6. 运行时按进入当前块的那一条边选择值。
7. 验证器拒绝不完整的 phi。
8. 取负会绕回相同位模式，后续加法也遵守位宽语义。

</details>

[研究题](research_questions.md) · [上游资料](references.md)
