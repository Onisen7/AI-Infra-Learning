# Day 8 · LeetGPU 入门与测试

课程与个人状态见 [进度](../../PROGRESS.md)。真实 CUDA 编译、运行验证与相关测量为 **GPU validation pending**。

## 1. Knowledge Framework

- 能区分平台调用合同、GPU kernel 和本地测试器。
- 用 CPU 参考值、尾部、守卫槽验证 Vector Add。
- 能解释小规模下设备事件和主机同步调用计时的不同。

前置是 [Day 2 的 Zip](../../01-GPU-Architecture/Day02/README.md) 与 [Day 7 的阶段验收](../../01-GPU-Architecture/Day07/README.md)。先确认 GPU-Puzzles 的逐项访问和 N=129 的末块边界。

### 学习时间安排

| 环节 | 时间 | 产出 |
|---|---:|---|
| 前置复查 | 30 分钟 | 手算一个上一课的边界 |
| 原理 | 65 分钟 | 图解数据路径和控制条件 |
| 基础补齐 | 35 分钟 | 写出关键公式并核对单位 |
| 源码阅读 | 45 分钟 | 标记 upstream 与本课的职责 |
| 实践 | 85 分钟 | 准备 Vector Add 提交，验证尾部并测量小规模调用 |
| 实验研究 | 65 分钟 | 写对照、结果记录和局限 |
| 拓展 | 30 分钟 | 提出可验证的改进 |
| 验收 | 40 分钟 | 完成自测与一个研究题方案 |

必做 395 分钟（6 小时 35 分钟）。选做约 45 分钟，复现实验报告中的拓展条件。

## 2. Fundamentals

向量逐项加法定义为 `C[i]=A[i]+B[i]`。调用者提供 N 个 FP32 输入与可写结果缓冲。每个线程负责一个下标，块数 `N/B + (N%B != 0)`。N=129、B=128 时启动 2 个块，仅第二块的 lane 0 写结果。N=0 的本地适配器直接返回，避免零块 launch。平台测试的合法 N 以页面为准。

```text
平台/本地测试器：准备 device pointers → solve(A,B,C,N) → 验证 C
kernel：线程索引 i → 判断 i<N → 读 A[i]、B[i] → 写 C[i]
```

按模型每项一加两读一写，共 12 B 的算法数据。小规模下启动与同步的固定开销可能显著。设备 Events 在 stream 边界测量一批 launch，主机时钟的单次测量包含同步等待。比较之前分别保留单位与计时范围。

## 3. Prerequisites

先读 [数组与指针](../../knowledge-base/cpp/arrays.md) 与 [线性访存](../../knowledge-base/gpu/global-memory-coalescing.md)。`const float*` 限制输入指针的读写语义，`extern "C"` 用于平台认可的符号约定。

## 4. Source Code Analysis

[LeetGPU 主页 CUDA 样例](https://leetgpu.com/) 演示 `solve(A,B,C,N)` 入口、单线程覆盖单元素和取整后启动。 [本课提交文件](examples/vector_add_solution.cu) 独立实现，启动后检查错误并等待结束。[本地测试器](examples/vector_add.cu) 用同一底层 launch 进行测量，另实际调用一次 `solve` 校验正确性。

## 5. Project Practice

先从 CPU 模型的 `[0.5,-2,5]+[0.25,3,-1]` 得到 `[0.75,1,4]`，再用尾部守卫验证不写第 N 项。准备平台提交时，在 [Vector Addition](https://leetgpu.com/challenges/vector-addition) 选择 CUDA，将 [提交文件](examples/vector_add_solution.cu) 的实现放入编辑器。核对当前 starter 的声明，若编辑器提供头文件或不同链接声明，保留平台模板的声明和 `solve` 参数约定。通过 Test 再 Submit，记录实际状态、GPU 与规模。平台评测仍待运行。

从仓库根运行 [本地模型](examples/vector_add_model.py) 和 [CUDA 示例](examples/vector_add.cu)。CPU 需要 Python 3.10+，GPU 路径需要 NVIDIA GPU、nvcc 和 C++17，或使用 [Colab Notebook](experiments/day08_colab.ipynb)。

```bash
python -B 02-CUDA-Basics/Day08/examples/vector_add_model.py
python -B -m unittest discover -s 02-CUDA-Basics/Day08/tests -v
mkdir -p build/day08
nvcc -O3 -std=c++17 -lineinfo 02-CUDA-Basics/Day08/examples/vector_add.cu -o build/day08/vector_add
./build/day08/vector_add --check
./build/day08/vector_add > build/day08/day08-gpu.csv
```

先保存 GPU 型号、驱动与 nvcc 版本。若对拍报错，按最小失败尺寸重跑 `--check` 并核对本课边界。

## 6. Experimental Research

在 N=1、128、1024、1048576 上分别记录设备批次均摊毫秒和主机同步单次微秒。见 [实验报告](experiment_report.md)。

## 7. Research Extension

考虑让每线程处理多个元素，或在同样 N 下改变 block size。先保持逐元素对拍及守卫验证，再比较大规模带宽。Day 9 将显式定位 launch 与执行错误。

## 8. Assessment

验收条件为前六题至少答对五题、本地 CPU 测试通过，并能写出一项可复现实验。GPU 运行条件具备时，再附实机日志与原始 CSV。

1. 输出是否需要由 solve 分配？
2. N=1003、B=128 有几个块？
3. 为什么需要 i<N？
4. N=0 应如何处理？
5. 为什么 a、b 声明 const？
6. 主机计时是否包含同步等待？
7. 为什么不能用两列中位数之差作为精确 launch 开销？
8. 平台判题前最少要测哪些边界？

<details>
<summary>参考答案</summary>

1. 不需要，调用者传入可写 device pointer。
2. 8。
3. 最后一个块的部分线程没有有效元素。
4. 本地适配器直接返回，保留输出守卫。
5. 算子只读入向量。
6. 本课 host_synchronized 指标包含等待。
7. 单位与边界要对齐，两种聚合、调度和计时开销不同。
8. 至少单项、整块、多一项、非整块和包含负数或小数的数据。

</details>

继续 [开放性研究题](research_questions.md)，需要查证时看 [上游资料](references.md)。
