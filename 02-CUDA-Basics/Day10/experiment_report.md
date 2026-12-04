# Day 10 · 二维索引实验报告

## Experiment Objective

为矩形、带 padding 的 FP32 矩阵实现二维逐元素加法，验证逻辑结果与守卫区。

## Hypothesis

分离 rows、cols 与每个 leading dimension 可同时处理两维尾块和不同的物理行距。合并访问还受行跨度和元素对齐影响。

## Hardware Environment

本地 Windows 用 CPU 验证教学模型。真实 NVIDIA GPU 型号、compute capability、驱动和时钟在 Colab 或其他 GPU 机器实测时记录。

## Software Environment

CPU 测试使用 Python 3.12 标准库，代码支持 Python 3.10+。GPU 路径使用 CUDA Toolkit、nvcc 和 C++17。运行前保存 `nvidia-smi`、`nvcc --version` 与提交号。

## Implementation

每线程使用独立 x、y 公式。A、B、C 的 ld 分别为 cols+3、cols+5、cols+7。输入 padding 与输出 guard 填特殊值。

入口为 [本地模型](examples/matrix_model.py)、[CUDA 示例](examples/matrix_add.cu) 和 [Colab Notebook](experiments/day10_colab.ipynb)。

## Correctness Verification

对 1×1、2×17、9×7、8×16、9×17、73×130 测逐元素与守卫区。CPU 使用不同 row/col 的表达式，避免方阵和对称值掩盖坐标错误。

## Benchmark Methodology

固定 block=(16,8)。测量 73×130 与 257×513，排除 H2D、D2H、分配和结果校验。可为同一矩阵另编译 (32,4) 比较；记录 grid 与行距。若报告逻辑带宽，用 12×rows×cols B 作分子并明确单位。

共享计时器先预热 5 次并同步，再用 CUDA Events 收集 7 组样本，每组 10 次，取单次均摊毫秒的中位数。

## Raw Results

[记录表](benchmark_results.csv) 仅保留预填的配置或阶段。真实运行时从 Notebook 下载原始 CSV 与运行环境，避免把模型结果填进 GPU 字段。**GPU validation pending**。

## Analysis

73×130 对应 grid=(9,10)；右下块只有 1×2 有效。CPU 示例输出保留了两处行 padding 和一个末尾 guard。GPU 还需验证布局和真实内存行为。

## Limitations

课堂只测正维度、常规 row-major 与小型正步幅，覆盖不了任意张量广播或负步长。

## Conclusion

本课 4 项 CPU 单元测试通过。真实 CUDA 编译、实机对拍与本课的设备观测仍为 Pending。

## Future Work

更换实际行距和形状，记录 sector 与真实 bytes，复用下标验证 Day 11 转置。
