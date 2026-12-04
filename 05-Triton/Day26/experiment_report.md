# Day 26 · Affine–ReLU 融合实验

## 假设和环境

在相同 Triton 与设备设置下，融合减少 host launches 与 Tensor memory requests，收益大小受 cache、运动量、编译与设备限制。当前 **GPU validation pending**。

## 方法

按 [命令](README.md#5-project-practice) 验证 1、255、256、257、513，使用输出 guard 和 PyTorch 的精确对拍。固定 N=4,099 及 1,048,579，两版 BLOCK=256，GPU 输入和中间张量预分配。预热 5 次后测 7×10 次完整路径，并取中位单次时间。

24N、8N 是源代码逻辑请求而非 DRAM 计数。可额外用 Nsight Systems 捕获 kernel 时间线，也可用 Nsight Compute 检查实际字节。相同版本和 shape，分别保存两个工具的证据和 CUDA events。记录 GPU、CUDA、PyTorch、Triton 版本及 Git SHA。

## 结果与结论

在 [CSV 模板](results/benchmark-template.csv) 填入真实时间。CPU 数据只用于验证数学与模型，GPU timing 与 profiler 均 Pending。
