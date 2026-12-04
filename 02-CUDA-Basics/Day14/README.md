# Day 14 · CUDA Kernel 阶段验收

重跑 Day 8–13 的正确性用例，选择一组实验记录测量边界，并追踪一个 kernel 的设备时间线。当前 **GPU validation pending**。

## 1. Knowledge Framework

把编译、启动、执行完成、CPU 对拍和性能记录组织成可重复的验证流程。输出包含环境、Git SHA、执行命令和实际结果。课程生成状态、学习验收状态与硬件实验记录各有独立依据。

### 学习时间安排

| 环节 | 时间 | 产出 |
|---|---:|---|
| 回顾边界和故障模式 | 70 分钟 | 写出六课的代表性失败用例 |
| 正确性与复现原理 | 65 分钟 | 标注编译、提交和完成边界 |
| 上游工具源码 | 45 分钟 | 跟踪 API 失败怎样传给进程 |
| 统一验收实操 | 105 分钟 | 重跑 CPU 及可用的 GPU 检查 |
| 测量复现 | 80 分钟 | 独立记录一组 benchmark 或时间线 |
| 自测 | 40 分钟 | 完成答题和故障复盘 |

必做 405 分钟（6 小时 45 分钟）。选做 45 分钟，用 Compute Sanitizer 复核 device memory 越界。

## 2. Fundamentals

编译通过只说明工具链接受程序。launch 之后立即查询错误能捕获部分配置和参数错误。CUDA kernel 可能在 host 返回后才执行，部分失败要在同步点观察。成功的运行仍要与 oracle 对拍。

| 课程 | 正确性主线 | 值得保留的边界 |
|---|---|---|
| [Day 8](../Day08/README.md) | 逐元素 Vector Add | 线程数不能整除输入 |
| [Day 9](../Day09/README.md) | H2D → kernel → D2H | 启动错误和同步错误的定位 |
| [Day 10](../Day10/README.md) | 2D 矩阵逐元素 | 宽高不同及 padded stride |
| [Day 11](../Day11/README.md) | 转置的坐标对应 | 双方向尾块与物理行距 |
| [Day 12](../Day12/README.md) | 两段归约 | partial 数跨线程块大小 |
| [Day 13](../Day13/README.md) | 流内三步依赖 | 双槽复用后的单元素尾块 |

## 3. Prerequisites

跳读 [Day 9](../Day09/README.md) 的 CUDA 错误模型及 [Day 13](../Day13/README.md) 的完成边界。理解进程退出码、`subprocess.run(check=True)`、构建目录和重定向。记录 Git SHA 能定位你实际执行的版本。对应环境也影响 benchmark 的复现性。

## 4. Source Code Analysis

阅读 [仓库的 CUDA API wrapper](../../01-GPU-Architecture/cuda_check.cuh)。跟踪表达式怎样展开、`check_cuda` 怎样输出调用点与退出状态。再读 [Day 13 示例](../Day13/examples/stream_pipeline.cu) 的 `cudaGetLastError` 和 `cudaStreamSynchronize`。理解调用成功只说明对应阶段的检查通过，而 Python runner 会顺着退出码传播失败。

## 5. Project Practice

[验收工具](examples/acceptance.py) 默认重跑 Day 8–13 的 Python 测试，使用各课独立的测试发现目录。有 NVIDIA GPU 与 nvcc 时传 `--gpu`，依顺序编译并执行六个 `--check`。它为每天生成独立二进制，编译失败时直接退出。使用 [Colab Notebook](experiments/day14_colab.ipynb) 时需有包含这六课的同版本 checkout。

```bash
git rev-parse HEAD
python -B 02-CUDA-Basics/Day14/examples/acceptance.py
python -B -m unittest discover -s 02-CUDA-Basics/Day14/tests -v
nvidia-smi
python -B 02-CUDA-Basics/Day14/examples/acceptance.py --gpu
```

## 6. Experimental Research

任选 Day 11 或 Day 13 的 benchmark 重跑两遍并分别保存原始输出。先确定设备时间还是端到端墙钟，再核对预热、重复数与输入。写下实验变量和结论能覆盖的范围。[实验报告](experiment_report.md) 提供独立命令与结果字段。

## 7. Research Extension

在运行工具前后比较性能分布可帮助看出 profiler 的干预。把同一设备上的基本结果存为基线。换设备后看趋势时应重新确认数据、计时口径和硬件信息，再解释可比较的部分。

## 8. Assessment

验收条件为 CPU 套件通过，能独立定位一次失败在哪个阶段，且八题至少答对六题。有 NVIDIA GPU 时追加正确性日志和一组可重复实验。未执行的 GPU 项记为 Pending。

1. 编译成功能排除运行时越界吗？
2. 立即检查 launch 的返回状态后，还需要在哪个边界检查？
3. 一个矩阵 kernel 应选什么输入来暴露行距错误？
4. 哪个 Day 12 输入会让第二段线程 0 处理两个 partial？
5. Day 13 什么时候能读主机输出？
6. 为什么验收 runner 要在编译失败时退出？
7. 怎样保存可比较的两次 benchmark？
8. 用什么证据支持“两个设备操作确实重叠”？

<details>
<summary>参考答案</summary>

1. 不能，运行时地址还取决于输入与线程索引。
2. 在设备同步或流同步等完成点检查执行结果。
3. 使用非方阵、双方向尾块和物理行距大于逻辑宽度的输入。
4. N=16385，128 元素一块会生成 129 个 partial。
5. 对应 D2H 完成且流同步返回后。
6. 避免执行上一次构建留下的二进制，产生错误证据。
7. 保存 SHA、硬件环境、准确命令、计时区间与原始输出，比较同一口径。
8. 用 profiler 的设备时间线确认两段运行时间交叠。

</details>

用 [研究题](research_questions.md) 完成阶段复盘，并对照 [参考资料](references.md)。
