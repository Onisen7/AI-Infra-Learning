
# Day 3 · 连续与跨步读取实验报告

## Experiment Objective

用单 warp 模型预测扇区请求，再用 CUDA 检验 stride 变化对运行时间、有效逻辑带宽和缓存请求的影响。

## Hypothesis

固定逻辑读写总量，增大 stride 会增加单 warp 的读扇区数，直到每个 lane 占一个扇区。运行时间可能随之增加。不同 warp 访问同一 tile 时可复用扇区，因此 DRAM 流量和时间倍率需实测。

## Hardware Environment

本地 CPU 用于索引和扇区模型。真实 GPU 型号、compute capability、显存及 L2 大小待测。GPU 运行时可用 Colab、Kaggle 或有相应工具的云机器。

## Software Environment

本地模型仅需 Python 3.10+。GPU 路径需要 NVIDIA CUDA Toolkit、nvcc、兼容驱动与 C++17。记录 `nvcc --version`、`nvidia-smi`、运行命令和提交号。CSV 记录设备名称、compute capability、CUDA driver/runtime API 版本与采样参数。

## Implementation

[CPU 模型](examples/memory_model.py) 将活跃 lane 的字节地址映射为 32 B 扇区。[CUDA 程序](examples/coalescing.cu) 用同一 kernel 对每个完整 tile 按列读取并连续写回，末尾不足一个 tile 按原序复制。stride=1 是连续基线，2、4、8、16、32 是对照组。[Colab Notebook](experiments/day03_colab.ipynb) 提供上传、编译、尾部校验和默认测量步骤。

## Correctness Verification

CPU 用例验证对齐、失配、部分 warp、地址重排、同址读取和空集合。独立 Python 参考通过二维分块转置对照索引公式，逐配置复核每个元素只出现一次。CUDA 每个配置先用特殊字节值填充输出，运行一次并同步，再复制回主机逐项对照。运行 N=1025 额外覆盖非整除末尾。CPU 模型不能验证 CUDA 启动、API 或硬件执行。

## Benchmark Methodology

- 固定 N=2²²、FP32、128 线程每块、一轮每元素 1 次读取与 1 次写入。重用缓冲区并维持同一个 kernel。逻辑读写总计 8N B。
- 正确性校验后预热 5 次。用同一 stream 的 CUDA Events 对 10 次启动一组计时，对终点同步，除以 10 得到均摊毫秒。重复 11 轮，取中位数。记录运行顺序与时钟。有效逻辑 GB/s = 8N / (median_ms × 10⁶)。
- 定量对照各 stride 的中位数与逻辑带宽。把同配置重跑至少三次后，再判断差异能否超过重复波动。小数据和热缓存都可能影响结果。
- 进阶使用 Nsight Compute 的 Memory Workload Analysis。若环境安装 `ncu` 且允许访问计数器，可分别在独立进程分析两个 stride。下例采一轮匹配 kernel。Profiler 的 replay 或缓存控制可能影响时间，正常计时用上面的 CUDA Events。

```bash
ncu --section MemoryWorkloadAnalysis_Tables --kernel-name regex:copy_pattern --launch-count 1 ./build/day03/coalescing 4194304 1
ncu --section MemoryWorkloadAnalysis_Tables --kernel-name regex:copy_pattern --launch-count 1 ./build/day03/coalescing 4194304 8
```

## Raw Results

[结果表](benchmark_results.csv) 仅预填默认配置，实测字段留空。保留运行生成的原始 CSV，不用理论扇区数填写测量字段。CUDA 实验为 **GPU validation pending**。

## Analysis

理论对齐完整 warp 的读扇区数为 4、8、16、32、32、32。先比较 profiler 中全局读的 L1/TEX Sectors/Req，再查看 L2 与 DRAM 读写。不同 warp 访问的列可能落入同一扇区，cache 命中可让 DRAM 流量增长幅度小于请求层变化。写回地址模式固定，可帮助定位差异来源。

## Limitations

同一个时间采样批次会重用 GPU 缓冲区。对不同 stride，完整 tile 大小不同，复用位置和时序也会有差异。时间受到地址运算、缓存、并发、频率和显存带宽共同影响。Colab 可能缺少 profiler 或计数器权限。理论模型与运行时指标均应注明具体层级。

## Conclusion

归档时在 Windows（Python 3.12）运行 6 项 CPU 测试，全部通过，覆盖地址对齐、非满 Warp、重复地址、lane 重排，以及 6 组 stride 在整 tile 和非整 tile 尺寸下与独立 CPU 转置对拍。Notebook 通过结构和代码单元语法检查。本地缺少 NVIDIA GPU 与 nvcc，真实 GPU 编译、正确性、事件耗时和 profiler 计数均为 Experiment Pending。

## Future Work

固定 stride 和写回布局，分别改变 N 与读取基址偏移。若设备支持，记录 L2 缓存命中和 DRAM 读写，再对照不同数据规模。后续用 shared memory tile 比较完整矩阵转置的实现。
