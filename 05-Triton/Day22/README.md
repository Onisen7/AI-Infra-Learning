# Day 22 · Triton Program ID、arange 与 mask

用 Triton-Puzzles 的 Constant Add 练习理解一维 program grid 和尾部掩码。当前 **GPU validation pending**。

## 1. Knowledge Framework

从 CUDA 的手工线程映射过渡到 Triton block 编程。能算 grid 长度、分辨 program_id 和元素 offsets、用掩码保护 load/store，并以相同算术与 PyTorch 对拍。

### 学习时间安排

| 环节 | 时间 | 产出 |
|---|---:|---|
| Triton 运行模型 | 70 分钟 | 从 N 与 block 画出 program grid |
| offsets 与 mask | 80 分钟 | 手算两个边界位置 |
| 上游教程与练习 | 55 分钟 | 完成 Constant Add 原理推演 |
| CPU/GPU 对拍 | 95 分钟 | 验证整块、尾部和输出守卫 |
| 性能实验 | 75 分钟 | 对照两个 block 和 PyTorch |
| 自测 | 35 分钟 | 完成八题和一项研究设计 |

必做 410 分钟（6 小时 50 分钟）。选做 35 分钟，查看同一 kernel 的不同规模。

## 2. Fundamentals

**Program instance（程序实例）** 一次操作一小块逻辑数据。对 N=10、BLOCK=8，grid=ceil(10/8)=2。program 0 的 offsets 为 0 到 7，全有效。program 1 的 offsets 为 8 到 15，只有 8 和 9 有效。用 `offsets < N` 同时保护读与写。对屏蔽掉的读指定 `other=0.0`。本例没有跨元素运算，但输出边界仍需单独 mask。

```text
pid=0: [ 0  1  2  3  4  5  6  7]   mask=[1 1 1 1 1 1 1 1]
pid=1: [ 8  9 10 11 12 13 14 15]   mask=[1 1 0 0 0 0 0 0]
```

Triton 的 program 内有多个元素，下层 lane 与 warp 如何执行由编译器布局决定。BLOCK 是每个实例处理的逻辑块宽，和 CUDA 线程数不作一对一等式。

## 3. Prerequisites

复习 [Day 8 的尾部边界](../../02-CUDA-Basics/Day08/README.md)，理解 Python 函数装饰器和 PyTorch contiguous tensor。本课使用 `size>0` 的 GPU 样例。CPU 模型支持空数据，用于看清 grid 无工作时的行为。GPU 代码的常量 BLOCK 使用 2 的幂，满足此处 `tl.arange(0, block)` 的用法。

## 4. Source Code Analysis

跟读 [Triton-Puzzles 的 Puzzle 1](https://github.com/gpu-mode/Triton-Puzzles/blob/4d794abed02292081500ebf4b1e35cd5fc5fb019/Triton-Puzzles.ipynb) 和 [官方 Vector Addition](https://triton-lang.org/main/getting-started/tutorials/01-vector-add.html)。找到每个实例的起始索引、边界与 GPU launch。本课 [masked_add.py](examples/masked_add.py) 用固定常数 3 和带 guard 的输出验证 store mask。

## 5. Project Practice

[CPU 模型](examples/mask_model.py) 无额外依赖。GPU 路径使用 Linux CUDA 环境或 [Colab](experiments/day22_colab.ipynb)，需有支持当前 Triton 版本的 NVIDIA GPU、PyTorch CUDA 及 Triton。已有可用的 CUDA PyTorch+Triton 环境时直接运行。若 import 失败，再按官方环境文档安装兼容版本。

```bash
python -B 05-Triton/Day22/examples/mask_model.py
python -B -m unittest discover -s 05-Triton/Day22/tests -v
python -c 'import torch, triton; print(torch.__version__, triton.__version__, torch.version.cuda, torch.cuda.is_available())'
mkdir -p build/day22
python -B 05-Triton/Day22/examples/masked_add.py --check
python -B 05-Triton/Day22/examples/masked_add.py > build/day22/masked-add.csv
```

## 6. Experimental Research

对照 PyTorch `add(out=...)` 与 Triton BLOCK=256/1024，输入固定在 GPU，输出预分配。时间和算术规格见 [实验报告](experiment_report.md)。

## 7. Research Extension

下一课将 contiguous offset 扩展为二维地址与多个 stride。对逐元素算子而言，应先统一索引和边界，再尝试不同向量化程度或 warp 布局。

## 8. Assessment

验收条件为三个 CPU 测试通过，独立答对至少六题，并能写出最后一个 program 的有效 offsets。

1. N=10、BLOCK=8，grid 有多少个 program？
2. 第二个 program 的起始 offset 是多少？
3. `tl.arange(0, block)` 在这个公式中的作用是什么？
4. load mask 和 store mask 分别保护什么？
5. `other=0.0` 会把无效位置写成 0 吗？
6. BLOCK=256 能直接推出 256 个 CUDA 线程吗？
7. 为什么检查输出缓冲区的哨兵？
8. 为什么不把第一个 JIT 调用放进设备计时？

<details>
<summary>参考答案</summary>

1. 2。
2. 8。
3. 生成实例内位置向量，加入 program 的逻辑基址。
4. 前者阻止无效读取，后者阻止无效写入。
5. 它是无效加载 lane 的代替值。store mask 决定实际写入。
6. BLOCK 描述逻辑张量块，物理 thread 布局由编译器和 launch 参数决定。
7. 检测不会影响最后输出值的越界写入，例如写到了预分配 guard。
8. 固定 workload 的稳态比较要先完成编译和预热。

</details>

用 [研究题](research_questions.md) 与 [参考资料](references.md) 检查模型。
