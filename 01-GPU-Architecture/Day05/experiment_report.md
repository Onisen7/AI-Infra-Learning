# Day 5 · 同路径与交错路径的对照实验

## Experiment Objective

比较相同 CUDA kernel 上分组和交错的任务排列。先验证两者在逻辑索引上的输出完全一致，再观察硬件控制流及执行时间。独立用短分支探针说明高层控制流怎样转换为设备指令。

## Hypothesis

完整的 64 个任务组在 grouped 中形成两个同路径 warp，在 interleaved 中形成两个各含 16+16 lane 的混合 warp。如果标签分支的两段路径在设备上分别发出，交错可能增加动态路径操作，使 kernel 更慢。编译器处理、内存或其他瓶颈可能缩小差异。

## Hardware Environment

CPU 模型可本地运行。GPU 型号、compute capability、工具是否开放性能计数器、当次时钟和系统负载均待实测记录。可用 Colab 或其他 NVIDIA GPU 环境。

## Software Environment

CPU 使用 Python 3.10+ 标准库。CUDA 使用支持 `-arch=native` 的 nvcc 和 C++17。记录 `nvidia-smi`、`nvcc --version`、架构和 Git 提交。若旧工具链不支持该选项，按设备 compute capability 选择工具链支持的具体 `sm_` 目标。程序输出设备名、CUDA driver/runtime API 版本及计时参数。

## Implementation

[CPU 模型](examples/divergence_model.py) 推导物理槽到逻辑任务的映射与路径掩码。[CUDA benchmark](examples/warp_divergence.cu) 使用同一 kernel 处理两种输入布局，保留标签与数值的绑定。[短分支探针](examples/short_branch.cu) 仅供独立编译分析。[Colab Notebook](experiments/day05_colab.ipynb) 包含预检查、编译、实测和可选反汇编。

## Correctness Verification

主机生成唯一的逻辑任务顺序和 CPU 参考结果。按实际排列写入 `packed`，同时用每项参考结果的按位取反值初始化输出。运行一次 kernel 后同步、复制回主机，不改变逻辑结果含义地逐项对照。默认测试 N=1、33、64、65、129、1025。N<64 时两种排列一致。CPU 检查还覆盖完整组与残块的双射、标签总数和平衡条件、无符号溢出及有用 lane-slot 模型。

## Benchmark Methodology

- 固定 N=2²⁰、block size=128、两个路径函数各 32 次迭代、同一 kernel、连续的输入与输出以及相同逻辑工作量。重新排列任务时值和标签一起移动。
- 各运行一次完整正确性验证，预热 5 次后同步。用 CUDA Events 对 10 次发起做一组计时，终点同步后换算单次平均毫秒。重复 11 组，记录中位数、最小与最大值。吞吐单位 G 元素/s，计算式为 `N / (median_ms × 10⁶)`。
- 排列打包、H2D/D2H、分配和正确性对拍都在计时之外。默认先 grouped 后 interleaved。可在独立进程分别测量并交替先后顺序，减少热状态对比较的影响。要评估端到端收益时额外分别记录打包和恢复开销。
- 有 Nsight Compute 时可采实际的 `SourceCounters`，比较同一个标签判断对应的动态计数，区别边界检查和循环控制。Profiler 单独采样。普通时延用 CUDA Events 无 profiler 运行复测。

```bash
ncu --section SourceCounters --kernel-name regex:branch_kernel --launch-count 1 ./build/day05/warp_divergence 1048576 grouped 32 --check
ncu --section SourceCounters --kernel-name regex:branch_kernel --launch-count 1 ./build/day05/warp_divergence 1048576 interleaved 32 --check
cuobjdump -sass build/day05/warp_divergence
```

## Raw Results

[结果表](benchmark_results.csv) 只预填默认参数，保留测量与验证字段空白。**GPU validation pending**。收到真实运行结果后另存原始 CSV 和工具版本，再记录分析结论。

## Analysis

分组与交错在完整组内有不同的活跃 lane 组合，但总任务和分支比例一致。先检查实际生成的 SASS 中标签条件是否对应分支、带谓词的调用或其他选择形式，再对齐硬件计数。若组间耗时差落在重复波动范围内，优先扫描循环长度并核对动态指令与驻留限制。路径槽位模型不能直接转换成硬件吞吐率。

## Limitations

实验只覆盖整数且数据访问规则的 kernel。设备调度、编译器、寄存器和调用开销、时钟与缓存可能共同影响结果。公开 GPU 平台可能不提供 profiler 或计数器权限。分组成本被排除在 microbenchmark 之外。

## Conclusion

归档时在 Windows 上用 Python 3.12 运行了 8 项 CPU 单元测试，全部通过。N=65 时，分组与交错分别有 0 个和 2 个混合 warp，按逻辑索引恢复后的输出一致。Notebook 格式与代码单元也通过检查。本地没有 NVIDIA GPU 和 nvcc，GPU 编译、实机对拍、CUDA Events、PTX/SASS 和 profiler 的证据仍待补充。

## Future Work

改变每支的工作量、任务的实际重排成本及尾部大小，比较不同混合比例。再把分组策略与稀疏向量、可变长任务和 Day 6 归约中的活跃 lane 变化联系起来。
