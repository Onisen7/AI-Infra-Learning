# Day 25 · Softmax 精度和长行实验

## 环境和问题

验证减 max 与尾部 mask，量化低精度写回的允许误差。GPU、CUDA、驱动、PyTorch、Triton 和 Git SHA 须真实填写。当前 **GPU validation pending**。

## 方法

按 [主课](README.md#5-project-practice) 测 W=1、7、257、1025、2049 与 FP32/FP16。第一行分量整体加 1000，第二行减 1000（如存在）。PyTorch float64 从已存储的 logits 计算参考，然后转为目标 dtype。Triton 逐项验收分别采用 (rtol,atol)=(2e-5,1e-7) 与 (2e-3,2e-5)。行和的绝对误差阈值分别为 5e-6 和 1e-3。另查矩阵物理 padding。

正式计时 256 行，宽度 513、2049。预热 5 次，再用 CUDA events 测 7 组×10 次，每组平均单次取中位。仅测 Triton kernel，PyTorch 作为精度参考。保存原始 CSV。若要新增 PyTorch 性能对照，应先统一输出布局与测量范围。

## 结果

按 [CSV 模板](results/benchmark-template.csv) 写入设备时间。CPU 模型验证数值稳定性与合法输入。CUDA 编译、对拍与计时留 Pending。
