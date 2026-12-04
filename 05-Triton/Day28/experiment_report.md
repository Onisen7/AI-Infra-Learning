# Day 28 · Triton 与 CUDA 融合验收

## 问题与环境

验证同一个 FP32 affine–ReLU 运算的跨实现正确性与计时变化。记录 GPU、Toolkit、driver、PyTorch、Triton、编译参数与 Git SHA。当前 **GPU validation pending**。

## 方法

1. 通过 Day 26 和本课 CUDA 的 `--check`，保留不同 block 边界的正确性。固定输入构造和输出值，注意两边独立设置的 guard。
2. 默认形状为 4,099 与 1,048,579。三段 Triton 路径提交 3 个 kernel，两个融合路径各 1 个。所有缓冲预分配。首次 Triton JIT、H2D、D2H 与 CPU 参考在计时外。
3. 各路径预热 5 次，CUDA events 包住 7 组×10 次，取单次耗时中位。保存两个原始 CSV 和合并报告。同硬件下尽量交错重复，记录时钟和环境影响。
4. 比较 Triton separate / Triton fused 和 Triton fused / CUDA fused 的延迟比。跨实现合并的逻辑字节投放相同，仍可能因资源、指令和 GPU 调度造成不同。可另取 Nsight Systems 观察实际 launch 并核对设备工作区间。

## 结果

使用 [CSV 模板](results/review-template.csv) 记录实际运行，不填未经验证的比率或时间。CPU 测试可验证聚合与输入拒绝行为，GPU 证据单独保留。
