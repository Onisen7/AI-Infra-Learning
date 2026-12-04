# Day 22 · Triton 掩码与性能实验

## 问题与环境

固定每个有效元素加 3，验证不同 program 块宽不会污染尾部。在同一 GPU 环境测 PyTorch 的同一算术作为对照。GPU、driver、PyTorch、Triton 版本与 Git SHA 待实测填写。当前 **GPU validation pending**。

## 方法

1. 按 [命令](README.md#5-project-practice) 测 N=1、255、256、257、1023、1024、1025。CPU 模型另测空行与不合法 block。
2. 显式对拍每个输出，并确认 guard 完整。默认测 4,099 和 1,048,579 两个大小，Triton 试两个 block，PyTorch 预分配 `out`。
3. correctness 的首次调用完成对应配置的 JIT，随后再预热 5 次。用当前 CUDA stream 的 events 包住 7 组、每组 10 次计算。取单次平均的中位，H2D、分配和逐值检查在计时外。
4. 逻辑 GB/s = 2×N×4/(ms×10⁶)。小向量易受 kernel 提交和计时分辨率影响，保留多个独立运行并说明波动。

## 结果

使用 [CSV 模板](results/benchmark-template.csv)。其空列需来自真实 GPU。CPU 模型验证 offsets、mask 和 guard，未记录 device 性能。
