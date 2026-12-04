# Day 9 · CUDA 错误模型

课程与个人状态见 [进度](../../PROGRESS.md)。真实 CUDA 编译、运行验证与相关测量为 **GPU validation pending**。

## 1. Knowledge Framework

- 能写出显式 H2D、kernel、同步和 D2H 的完整调用链。
- 能通过安全的零线程 launch 定位配置错误，并解释错误记录的读取时机。
- 能区分 API 失败、执行失败与结果对拍失败。

前置是 [Day 8 的本地测试器](../Day08/README.md)。先在上一课指出 GPU buffer 的所有者，以及未及时检查时错误可能出现在哪个 API。

### 学习时间安排

| 环节 | 时间 | 产出 |
|---|---:|---|
| 前置复查 | 30 分钟 | 手算一个上一课的边界 |
| 原理 | 65 分钟 | 图解数据路径和控制条件 |
| 基础补齐 | 35 分钟 | 写出关键公式并核对单位 |
| 源码阅读 | 45 分钟 | 标记 upstream 与本课的职责 |
| 实践 | 85 分钟 | 记录启动、同步和 D2H 边界，复现安全的无效启动 |
| 实验研究 | 65 分钟 | 写对照、结果记录和局限 |
| 拓展 | 30 分钟 | 提出可验证的改进 |
| 验收 | 40 分钟 | 完成自测与一个研究题方案 |

必做 395 分钟（6 小时 35 分钟）。选做约 45 分钟，复现实验报告中的拓展条件。

## 2. Fundamentals

一个 kernel 的 `<<<...>>>` 只是向运行时提交工作。主机可先继续执行，GPU 的执行错误可能在同步或后续 CUDA API 上被报告。对单 kernel 诊断，紧接 launch 调用 `cudaGetLastError()` 读取并重置本线程的 last-error，再单独调用 `cudaDeviceSynchronize()` 等待完成。不能只凭第一处成功断定 kernel 已执行正确。

```text
cudaMalloc → H2D → kernel launch → launch check → synchronize → D2H → CPU 对拍 → cudaFree
                             配置错             执行/先前异步错       内容错需对照
```

`cudaPeekAtLastError()` 读取时保留 last-error。API 自身的返回值也要检查。带 `Memcpy` 或 `Async` 的命名不能单独决定所有同步行为，实际取决于方向、内存类型和 stream；本课用显式设备同步隔离执行阶段。

正例每项加 3，输入 `[2,-3,5,0,-7]` 输出 `[5,0,8,3,-4]`。负例用零线程 block，预期 `cudaErrorInvalidConfiguration` 在 launch 检查处出现。CPU 的“延迟失败”只用注入的阶段结果教如何停止，实际异步错误仍需在 GPU 检查。

## 3. Prerequisites

阅读 [CUDA 错误边界](../../knowledge-base/gpu/cuda-error-boundaries.md)。H2D 和 D2H 分别代表主机到设备和设备到主机，last-error 属于调用的主机线程。

## 4. Source Code Analysis

[NVIDIA vectorAdd.cu](https://github.com/NVIDIA/cuda-samples/blob/5443602d89ed99aede2e4b7bf329daddeadb320e/cpp/0_Introduction/vectorAdd/vectorAdd.cu) 当前固定版本用 `cudaMallocManaged` 创建托管数组，用 `cudaDeviceSynchronize()` 等待后比较 CPU 处理结果。[本课 CUDA 程序](examples/error_pipeline.cu) 用 `cudaMalloc` 加显式拷贝分开可观察阶段，专门记录 launch 检查与同步。

## 5. Project Practice

先在 CPU 模型中运行成功、立即拒绝和延迟失败三个路径。再在真实 GPU 用 `--check` 运行正例和零线程负例，或用 `--invalid-launch` 单独执行负例；该负例只有观察到预期 CUDA 状态才返回成功。

从仓库根运行 [本地模型](examples/error_model.py) 和 [CUDA 示例](examples/error_pipeline.cu)。CPU 需要 Python 3.10+，GPU 路径需要 NVIDIA GPU、nvcc 和 C++17，或使用 [Colab Notebook](experiments/day09_colab.ipynb)。

```bash
python -B 02-CUDA-Basics/Day09/examples/error_model.py
python -B -m unittest discover -s 02-CUDA-Basics/Day09/tests -v
mkdir -p build/day09
nvcc -O3 -std=c++17 -lineinfo 02-CUDA-Basics/Day09/examples/error_pipeline.cu -o build/day09/error_pipeline
./build/day09/error_pipeline --check
./build/day09/error_pipeline --check > build/day09/day09-gpu.csv
```

先保存 GPU 型号、驱动与 nvcc 版本。若对拍报错，按最小失败尺寸重跑 `--check` 并核对本课边界。

## 6. Experimental Research

以阶段顺序、错误码和数据对拍为实验证据，区别可复现的配置错误和需进一步定位的执行错误。见 [实验报告](experiment_report.md)。

## 7. Research Extension

对实际应用可用 Compute Sanitizer 检查内存访问，缩小输入并把多个阶段分开记录。生产 pipeline 需要按 stream 或事件划定同步粒度，避免将设备全局同步留在无关路径。

## 8. Assessment

验收条件为前六题至少答对五题、本地 CPU 测试通过，并能写出一项可复现实验。GPU 运行条件具备时，再附实机日志与原始 CSV。

1. 为什么 cudaGetLastError 成功后还要同步？
2. Peek 与 Get 的区别？
3. 零线程块用于验证哪个阶段？
4. CPU 注入的延迟错误能证明 GPU 行为吗？
5. 输出错误但 CUDA API 成功意味着什么？
6. H2D、D2H 各向哪个方向？
7. 多个 launch 堆在一起时错误报告为何难归因？
8. 本课为什么保存阶段和错误名？

<details>
<summary>参考答案</summary>

1. 提交成功时 GPU 可能还在运行。
2. Peek 保留 last-error，Get 读取并重置。
3. 无效配置的 launch 检查。
4. 只能验证教学模型的记录与停止逻辑。
5. 算法、边界或数据仍可能有错，需要 CPU 对拍。
6. 分别主机到设备、设备到主机。
7. 后续 API 可能返回之前的异步错误。
8. 便于把失败定位到提交、执行或资料验证。

</details>

继续 [开放性研究题](research_questions.md)，需要查证时看 [上游资料](references.md)。
