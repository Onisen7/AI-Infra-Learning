# Day 29 · 扫描结果与错误位置

## 实验问题

词法分析能否在移动、合并空白之后保持 token 类别和内容，并准确反映每个 token 的位置？

## 可复现方法

从仓库根目录执行 [课程命令](README.md#5-project-practice)。先手算 token，再核对类别、原文、起止位置和 EOF。基线是纸笔结果，变量是空白、换行、数字长度与非法字符。对新增用例，至少写出一个位置断言。

本课 CPU 测试使用 Python 3.12。四个检查覆盖手算结果、多字符 token、多行和空输入，以及非法字符。GPU 与 LLVM 工具链均非运行依赖。**Experiment Verified（CPU 功能）**。

## 选做计时

从 examples 目录运行 `python -B -m timeit -r 7 -n 100 -s 'from lexer import lex; text="1234+5678 " * 100' 'lex(text)'`。正式记录时先额外执行一次命令热身，再用同一 Python、同进程采样设置比较字符数相同而 token 数不同的输入。该命令终端只展示最快一轮，若要报告中位数，用 `timeit.repeat` 保存七轮并计算中位数。计时覆盖 token 构造，排除打印和文本准备。

计时与硬件环境留待实际填写。[采样模板](results/samples-template.csv)
