# Day 9 · CUDA 错误模型实验报告

## Experiment Objective

完整记录显式 H2D、提交检查、执行同步及 D2H，观察安全的配置错误被报告的位置。

## Hypothesis

无效 block 几何在 launch 检查被发现。合法 launch 经过同步和回传后仍要独立校验数据。

## Hardware Environment

本地 Windows 用 CPU 验证教学模型。真实 NVIDIA GPU 型号、compute capability、驱动和时钟在 Colab 或其他 GPU 机器实测时记录。

## Software Environment

CPU 测试使用 Python 3.12 标准库，代码支持 Python 3.10+。GPU 路径使用 CUDA Toolkit、nvcc 和 C++17。运行前保存 `nvidia-smi`、`nvcc --version` 与提交号。

## Implementation

正常模式从主机复制五个整数，kernel 在有效下标加 3，等待并读回。负例仅给零线程 block，且 size=0；正常执行路径不会被引入越界访问。

入口为 [本地模型](examples/error_model.py)、[CUDA 示例](examples/error_pipeline.cu) 和 [Colab Notebook](experiments/day09_colab.ipynb)。

## Correctness Verification

默认输出应为 [5,0,8,3,-4]。--check 还检查负例真实错误名应为 cudaErrorInvalidConfiguration。CPU 测试证明注入的错误状态不会走到 D2H，设备语义仍由实机验证。

## Benchmark Methodology

本课采阶段与实际 status，不做性能基准。正常模式和 --invalid-launch 可分开运行并记录各自的 stderr 与退出码。用 --check 汇集两种受控情况并保存原始日志。可选 compute-sanitizer --tool memcheck ./build/day09/error_pipeline 验证正常路径。


## Raw Results

[记录表](verification_results.csv) 仅保留预填的配置或阶段。真实运行时从 Notebook 下载原始 CSV 与运行环境，避免把模型结果填进 GPU 字段。**GPU validation pending**。

## Analysis

比较记录中最早失败的阶段与配置条件。真实执行错误可在同步或其他后续 API 上报告。CPU 注入的执行失败不是实际 CUDA 错误。

## Limitations

负例只验证配置失败，没有触发或实测设备内存故障。只有一条默认 stream，不能概括多 stream 的错误传播。

## Conclusion

本课 4 项 CPU 单元测试通过。真实 CUDA 编译、实机对拍与本课的设备观测仍为 Pending。

## Future Work

调试实际异步错误时缩小复现输入、记录每次 launch 的标签，必要时用隔离进程和 Compute Sanitizer。
