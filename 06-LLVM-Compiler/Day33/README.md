# Day 33 · LLVM 验证、常量折叠和 CPU 执行

假如有人把 `2 + 3 * 4` 编译成 `ret i64 15`，LLVM 会接受这条类型正确的指令。你会用什么办法抓住这个错误？今天让原始 IR 和优化后的 IR 都实际执行，再用之前的解释器核对。

## 1. Knowledge Framework

理解验证器、优化 pass 和执行结果各自提供的证据，能跟踪常量折叠（constant folding），并用一次本机 JIT 对拍定位算错的代码。先完成 [Day 32 的 IR 验证](../Day32/README.md)。

### 学习时间安排

| 环节 | 时间 | 产出 |
|---|---:|---|
| 手算与错例 | 60 分钟 | 写一份合法但错误的 IR |
| 理解编译阶段 | 70 分钟 | 区分验证、变换与执行 |
| 读上游实现 | 50 分钟 | 定位优化和 JIT 的入口 |
| 运行三路对拍 | 105 分钟 | 保存优化前后 IR 和数值 |
| 边界实验 | 75 分钟 | 比较变量和常量 |
| 自测 | 40 分钟 | 解释每种证据 |

必做 400 分钟。选做 45 分钟，比较第一次编译与重复调用。

## 2. Fundamentals

把同一个输入交给三条路径。

```text
表达式 → AST → 树解释器 → 参考值 14
          └→ IR → LLVM 验证 → 本机执行 → 14
                └→ 指令合并 → LLVM 验证 → 本机执行 → 14
```

乘法的两个操作数是常量，优化器可提前得到 12，再得到 14。优化后看到 `ret i64 14` 就可以对照左侧两步。若改成 `2+x*4`，调用前才知道 `x`，所以仍需要按参数产生结果。JIT（即时编译）在当前机器上生成本机代码，再调用这个函数。

## 3. Prerequisites

复习 [AST 解释器](../Day31/README.md) 与 [Day 32 的单基本块 IR](../Day32/README.md)。代码只执行自己生成或课程测试中手写的纯整数函数。检验 IR 的类型和结构、对拍数学结果、测量性能是三种独立实验。

## 4. Source Code Analysis

[Kaleidoscope 第 4 章](https://llvm.org/docs/tutorial/MyFirstLanguageFrontend/LangImpl04.html) 将验证、函数优化和 JIT 组织为不同步骤。读 [compare_ir.py](examples/compare_ir.py) 的 `simplify` 和 `compare`。前者只调用教学所需的指令合并 pass，后者将结果与 Day 31 的树解释器对拍。

## 5. Project Practice

先在 Python 3.12 环境安装 llvmlite 0.49.0。第一条输出两份 IR，结尾三路值为 14。第二条结尾是 -10。Colab 可先安装依赖，再打开 [CPU Notebook](experiments/day33_colab.ipynb)。

```bash
python -m pip install llvmlite==0.49.0
python -B 06-LLVM-Compiler/Day33/examples/compare_ir.py "2 + 3 * 4"
python -B 06-LLVM-Compiler/Day33/examples/compare_ir.py --bind x=-3 "2 + x * 4"
python -B -m unittest discover -s 06-LLVM-Compiler/Day33/tests -v
```

若值有差异，先比较 Day 31 的树和值，再看是哪条 IR 变化后首次出现分歧。

## 6. Experimental Research

使用常量表达式、带参数表达式及越过 64 位最大值的输入做前后对照。加入一个结构合法但返回错误值的模块，观察验证器和对拍各自的结果。 [实验报告](experiment_report.md)

## 7. Research Extension

如果你想比较性能，把第一次生成和 JIT 编译耗时与执行时间分别记录。单次函数体很短时，Python 调用边界可能掩盖机器指令的变化。

## 8. Assessment

验收条件为四项测试通过、八题答对六题，并能指出一个通过验证却语义错误的例子。先写理由，再展开答案。

1. `ret i64 15` 为什么能通过 verifier？
2. 哪个组件负责给出 14 的独立依据？
3. 常量折叠提前算了哪两步？
4. x 未给定时为什么还要保留计算？
5. 优化后为什么再验证？
6. 哪个阶段生成本机代码？
7. 常量折叠能否随意改变整数位宽？
8. 测 JIT 首次耗时和函数稳态性能是否用同一个区间？

<details>
<summary>参考答案</summary>

1. 类型与函数签名一致，函数控制流合法。
2. Day 31 的树解释器。
3. 3*4 与 2+12。
4. 结果随调用参数改变。
5. 变换结果同样要遵守 IR 类型与结构规则。
6. JIT 阶段。
7. 需要遵守同一位宽和溢出语义。
8. 各自划定区间并分别保存结果。

</details>

[研究题](research_questions.md) · [上游资料](references.md)
