# Day 40 · MLIR CPU 执行 · 从模块拿回真正的矩阵

前两课已经看见广播、加法和循环。今天实际执行这个张量模块。先算 `A[1,2]=6` 加上该列偏置 `30` 得到 `36`，再把机器返回的矩阵逐项核对。

## 1. Knowledge Framework

能分清编译器生成的模块、运行时加载的模块和实际输出，能用同样的 f32 算术对拍正负输入、单列与精度边界。前置是 [Day 39 的降层观察](../Day39/README.md)。

### 学习时间安排

| 环节 | 时间 | 产出 |
|---|---:|---|
| 预测输出 | 60 分钟 | 写出两种形状的手算输出 |
| 模块与调用约定 | 75 分钟 | 标注编译、加载、调用、读回 |
| 上游资料 | 45 分钟 | 定位 CPU backend 和 runtime |
| 实际运行对拍 | 105 分钟 | 用同一个参考检查两种形状 |
| 误差与复现 | 75 分钟 | 验证 2^24 附近的 f32 结果 |
| 独立验收 | 40 分钟 | 解释一次可定位的差错 |

必做 400 分钟。选做 40 分钟，单独计量编译后重复调用。

## 2. Fundamentals

```text
MLIR 文本 → CPU 编译后端 → VMFB 字节
                         ↓
       f32 矩阵和向量 → 运行时函数 → 主机可见的数组
```

本课把张量模块交给 IREE 的 `llvm-cpu` 后端，得到 VMFB（IREE 可加载的模块字节）。运行时加载后才能调用 `bias_add`。两份输入用 NumPy 表示。输出转到主机后才能与 Python 参考比较。把形状、dtype、原始值和实际结果分开核对，发现不一致时容易知道是哪一步出错。

## 3. Prerequisites

回看 [Day 38 的参考实现](../Day38/README.md) 与 [Day 39 的 memref 和循环](../Day39/README.md)。今天从同一高层输入出发，使用 IREE 的完整 CPU 编译流程；Day 39 的 pass 流水线是独立的观察实验。

## 4. Source Code Analysis

查看 [IREE Python 文档](https://iree.dev/reference/bindings/python/) 中编译、加载和调用的接口。打开 [run_mlir.py](examples/run_mlir.py) 找到 `compile_cpu`、`load_vm_flatbuffer` 和读取结果的 `to_host`。最后两行数组断言分别验证输出正确与调用方的原 NumPy 输入。

## 5. Project Practice

安装与本地验证相同的编译器和运行时版本。默认例子应输出 `[[11,22,33],[14,25,36]]`。第二条运行例子的列数为 1，可看到 [2,-3,0] 加 -4 后成为 [-2,-7,-4]。也可先装依赖再用 [CPU Notebook](experiments/day40_colab.ipynb)。

```bash
python -m pip install iree-base-compiler==3.14.0 iree-base-runtime==3.14.0
python -B 07-MLIR-TVM/Day40/examples/run_mlir.py
python -B 07-MLIR-TVM/Day40/examples/run_mlir.py '[[2],[-3],[0]]' '[-4]'
python -B -m unittest discover -s 07-MLIR-TVM/Day40/tests -v
```

若运行返回类型不符，先检查 NumPy shape 和 dtype，确认调用与 MLIR 函数签名一致。

## 6. Experimental Research

用三个小输入验证矩形、单列和 2^24 附近的 f32 结果。记录编译器、runtime、CPU 与版本，保存输出。 [实验报告](experiment_report.md)

## 7. Research Extension

将编译与加载移出循环后才可测稳态。单独标出把结果读回主机的时间范围，随后比较同一张量计算的不同 schedule。

## 8. Assessment

验收条件为三项 CPU 测试通过、八题至少答对六题，能从输出追查一个形状或舍入差异。先写理由，再展开答案。

1. 源码最初是什么形式？
2. 哪个后端生成 CPU 可运行模块？
3. 运行时负责什么？
4. 为什么用 to_host？
5. 输入向量用什么 dtype？
6. 16777216+1 写回 f32 是多少？
7. 不同 CPU 能共享 host-target 产物吗？
8. 编译时间属于稳态调用吗？

<details>
<summary>参考答案</summary>

1. MLIR 文本。
2. llvm-cpu。
3. 加载模块、绑定输入并执行函数。
4. 得到 Python/NumPy 可以查看和比较的实际输出。
5. f32。
6. 舍入到 16777216。
7. host 目标针对编译机，迁移时应重新构建或显式选可移植目标。
8. 编译与调用要分别计时。

</details>

[研究题](research_questions.md) · [上游资料](references.md)
