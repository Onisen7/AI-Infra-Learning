# Day 15 · SGEMM 基线实验

## 问题与假设

验证单线程对应一个输出的朴素实现，为后续实际比较保存同形状设备时间。输入使用固定 FP32 初始化，CPU 参考在输入值转换为 double 后计算。比较可选库时保持缓冲布局一致。

## 环境

记录实际 GPU 型号、驱动、CUDA 版本、编译参数、Git SHA 和 cuBLAS math mode。当前 **GPU validation pending**。

## 方法

1. 按 [主课命令](README.md#5-project-practice) 测小矩形、行/列向量与尾块。
2. benchmark 各候选先跑一次并逐元素检查。容差为 1e−6 + 2K·epsilon(float)·Σ|AᵢₚBₚⱼ|，同时拒绝 NaN/Inf。该误差限适用于本课固定规模、无溢出或下溢的 FP32 算例。它是保守的运行校验，报告中还应保留实际最大绝对误差。
3. CUDA events 只覆盖默认 stream 上的计算操作。预热 5 次，每组包住连续 10 次调用，取单次平均设备时间，再取 7 组中位数。GFLOP/s = 2MNK / (milliseconds × 10⁶)。
4. 可选构建需安装 CUDA Toolkit 11+ 及 cuBLAS。使用 cuBLAS pedantic math，α=1、β=0。把 B 内存看成列主序 Bᵀ（N×K，ld=N），A 看成 Aᵀ（K×M，ld=K），输出 Cᵀ（N×M，ld=N）。同一块 C 内存按行主序读出原 C。

```bash
nvcc -O3 -std=c++17 -lineinfo -DWITH_CUBLAS 04-Kernel-Optimization/Day15/examples/sgemm_baseline.cu -lcublas -o build/day15/sgemm_with_cublas
./build/day15/sgemm_with_cublas --check
./build/day15/sgemm_with_cublas > build/day15/sgemm-cublas.csv
```

## 结果与结论

填入 [CSV 模板](results/benchmark-template.csv) 前保留真实原始输出。小形状可能被 launch 和计时分辨率支配。若无法复现 cuBLAS 或缺少硬件，保留对应结果为 Pending。
