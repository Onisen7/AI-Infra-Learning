# Day 35 · LLVM 阶段验收 · 从一行条件式到本机执行

你现在有 tokenizer、AST、解释器、IR 生成器和本机运行工具。今天用它们接力处理一行条件式，再用参考值确定整条流水线有没有算错。

## 1. Knowledge Framework

能从一条输入定位出错阶段，能画出条件式的两个分支，能分别证明 LLVM IR 合法、CPU 执行结果正确。先回顾 [Day 34 两条路径如何汇合](../Day34/README.md)。

### 学习时间安排

| 环节 | 时间 | 产出 |
|---|---:|---|
| 手算输入与分支 | 60 分钟 | 预测两个分支的返回值 |
| 回顾编译流水线 | 75 分钟 | 标出每层接受和输出的内容 |
| 对照上游 | 50 分钟 | 定位解析、IR、控制流入口 |
| 集成实践 | 105 分钟 | 运行原始和优化 IR |
| 验收实验 | 80 分钟 | 记录边界和反例 |
| 独立复盘 | 40 分钟 | 写出一条可定位的故障 |

必做 410 分钟。选做 35 分钟，比较优化前后 IR 的变化。

## 2. Fundamentals

用 `ifneg x-1 then -x+2 else x*3` 作例子。先计算 `x-1`，小于 0 才进入 then。手算两个临界值。

| x | 条件值 | 选中的表达式 | 返回值 |
|---:|---:|---|---:|
| 0 | -1 | -x+2 | 2 |
| 1 | 0 | x*3 | 3 |

词法层给出类别和位置，语法层用 `then` 和 `else` 把三段表达式分开。由 AST 生成 IR 后，LLVM 先检查类型和控制流，再让 CPU 真正执行。整个流程保留独立解释器。这样遇到合法但算错的 IR 时，仍有对照值可用。

## 3. Prerequisites

复习 [Day 29 的 token](../Day29/README.md)、[Day 30 的 AST](../Day30/README.md) 和 [Day 31 的回绕语义](../Day31/README.md)。新语法是课程自定义的顶层 `ifneg`。里面三段继续使用前几天的整数算式。

## 4. Source Code Analysis

把 [Kaleidoscope 第 2 章](https://llvm.org/docs/tutorial/MyFirstLanguageFrontend/LangImpl02.html) 的表达式解析与 [第 5 章](https://llvm.org/docs/tutorial/MyFirstLanguageFrontend/LangImpl05.html) 的条件分支对照。[mini_compiler.py](examples/mini_compiler.py) 的 `parse_program` 划分三段，`emit_program` 创建两个分支和一条 phi，`run` 对比解释器和两份 IR。

## 5. Project Practice

使用 [Day 33](../Day33/README.md#5-project-practice) 的 LLVM 环境。看第一条命令如何得到 14，第二条如何得到 2，然后自己把 x 改为 1 再跑。也可打开 [CPU Notebook](experiments/day35_colab.ipynb)。

```bash
python -B 06-LLVM-Compiler/Day35/examples/mini_compiler.py "2 + 3 * 4"
python -B 06-LLVM-Compiler/Day35/examples/mini_compiler.py --bind x=0 "ifneg x-1 then -x+2 else x*3"
python -B -m unittest discover -s 06-LLVM-Compiler/Day35/tests -v
```

如果报 `expected else`，回到输入三段式检查。若 LLVM 模块合法却输出错误，按条件、前驱和返回值的顺序读 IR。

## 6. Experimental Research

完成三条独立检查：手算分支和数值、保存 LLVM verifier 证据、运行优化前后的 IR 并对拍。 [实验报告](experiment_report.md)

## 7. Research Extension

今天的 IR 从树中直接表达低层指令。下一阶段将研究能保留张量形状和算子结构的 MLIR，观察何时应把高层信息逐步降成循环和内存访问。

## 8. Assessment

验收条件为Day 29–35 的测试能通过，至少答对八题中的六题，并能独立完成一次条件式端到端验收。先写理由，再展开答案。

1. 词法层给语法层传递什么？
2. 优先级在哪一层生效？
3. `ifneg 0 then 2 else 3` 返回什么？
4. 合并点怎样知道取哪一段值？
5. 怎样检查错误的参数绑定？
6. 验证器和解释器各做什么？
7. 优化后应保留什么？
8. 为什么张量编译可能想保留更高层次信息？

<details>
<summary>参考答案</summary>

1. token 类别、原文和位置。
2. 语法层。
3. 3。
4. phi 按前驱块选择。
5. 比较声明的名字和 AST 引用，再核对实际调用参数。
6. 验证器检查 IR 合法性，解释器算独立参考值。
7. 相同输入及算术语义下的可观察结果。
8. 形状和算子级依赖有助于在降成低层指令前分析和优化。

</details>

[研究题](research_questions.md) · [上游资料](references.md)
