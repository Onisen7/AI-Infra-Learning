# Day 30 · 语法分析 · 为什么 `3 * 4` 先组成一组

`2 + 3 * 4` 和 `(2 + 3) * 4` 用到了同样的数字。先分别写出你会先算的一步，再看语法分析器怎样把这个区别保存在树里。

## 1. Knowledge Framework

读完后能手画两棵 AST（抽象语法树），能预测减法连写时的分组，也能定位缺右括号、缺操作数与多余 token。开始前先完成 [Day 29](../Day29/README.md) 的五个词法单元练习。把扫描结果当作本课的起点。

### 学习时间安排

| 环节 | 时间 | 产出 |
|---|---:|---|
| 手画两棵树 | 65 分钟 | 标出两个表达式的根节点 |
| 运算层级和括号 | 70 分钟 | 用代码解释分组 |
| 读 LLVM 上游 | 45 分钟 | 跟踪如何处理乘法优先 |
| 本地实现和对拍 | 100 分钟 | 验证结构与错误位置 |
| 实验 | 75 分钟 | 记录同一运算符的结合方向 |
| 自测 | 40 分钟 | 为新表达式画树 |

必做 395 分钟。选做 35 分钟，设计支持右结合运算符的语法。

## 2. Fundamentals

AST 把操作放在父节点，把输入放在子节点。看根节点就知道哪一步合并两侧结果。

```text
2 + 3 * 4              (2 + 3) * 4
    +                       *
   / \\                     / \\
  2   *                   +   4
     / \\                 / \\
    3   4               2   3
```

代码分成三层。加减入口先问乘法入口「左边能吃到哪里」，乘法入口再问操作数入口。在读到 `2 + 3 * 4` 的 `+` 时，右边的乘法入口读走 `3 * 4`，整个乘法子树作为加法的右边。括号内重新调用加减入口，因此改变组合方式。连续减法每读一次就把已有的左子树包起来，`9 - 3 - 2` 组织为 `(9 - 3) - 2`。

## 3. Prerequisites

从 [Token 范围和 EOF](../Day29/README.md) 开始。递归是函数用同一套规则处理更小的问题。在读括号时，进入递归前已经消费左括号，因此游标会前进。树节点保留运算和内容，错误定位直接取当前 token 的行列号。

## 4. Source Code Analysis

[LLVM Kaleidoscope 第 2 章](https://llvm.org/docs/tutorial/MyFirstLanguageFrontend/LangImpl02.html) 的 `ParseExpression` 先处理左部，再让 `ParseBinOpRHS` 按优先级继续。本课 [expr_parser.py](examples/expr_parser.py) 把固定优先级写成三个函数，便于单步阅读。找到 `sum` 呼叫 `product` 的两个位置，再对照括号调用 `sum` 的位置。

## 5. Project Practice

先从输出找最外层符号。第一条结果为 `(+ 2 (* 3 4))`，第二条为 `(* (+ 2 3) 4)`。在终端或 [CPU Notebook](experiments/day30_colab.ipynb) 运行。

```bash
python -B 06-LLVM-Compiler/Day30/examples/expr_parser.py "2 + 3 * 4"
python -B 06-LLVM-Compiler/Day30/examples/expr_parser.py "(2 + 3) * 4"
python -B 06-LLVM-Compiler/Day30/examples/expr_parser.py "(2+3"
python -B -m unittest discover -s 06-LLVM-Compiler/Day30/tests -v
```

第三条会提示第 5 列缺 `)`。要追踪游标，在 `expect` 中临时输出当前 token。记录哪个调用消费了哪个符号，然后撤去调试输出。

## 6. Experimental Research

固定三个数字，只改变括号或优先级。用手画的根节点与打印结果对拍，再测试 2 个可疑的输入是否应该报错。 [实验报告](experiment_report.md)

## 7. Research Extension

运算符增多时可以把规则改成优先级表。比较固定函数层级与表驱动的写法需要调整哪些地方。后续课用同一棵 AST 解释计算，然后生成 IR。

## 8. Assessment

验收条件为五项测试通过，八题至少独立答对六题，并能手工画出两个同数字、不同括号的 AST。先写理由，再展开答案。

1. `1+2*3` 根节点是什么？
2. `(1+2)*3` 为什么改了根？
3. `9-3-2` 左子树是什么？
4. `-a*b` 的负号属于哪个节点？
5. `2 3` 为什么报错？
6. `2+` 缺什么？
7. 语法树里是否保留括号字符？
8. 哪一层判断 `a1` 的 token 类别？

<details>
<summary>参考答案</summary>

1. 加法。
2. 括号先形成一个加法操作数，乘法连接这个子树和 3。
3. 9-3。
4. 负号节点包住 a。
5. 解析完 2 后期待 EOF，却还有整数 3。
6. 加号右侧的操作数。
7. 实现用树形结构表达括号效果。
8. 词法层。

</details>

[研究题](research_questions.md) · [上游资料](references.md)
