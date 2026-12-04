# Day 24 · Masked Row Reduction 实验

## 问题与方法

固定不整齐行宽，检查真实 W 的归约分母。对照以 PyTorch `mean` 加 `sub` 表达两步，Triton 单个 kernel 做归约与广播。输出和均值缓冲都在计时前分配。当前 **GPU validation pending**。

按 [命令](README.md#5-project-practice) 运行 CPU 和 GPU 正确性。数据含正负 FP32，期望使用 double 计算均值再转回 FP32。逐项比较 `rtol=1e-6, atol=2e-6`，验证输出 padding 未改变。固定 1024 行，宽度 65/513。预热 5 次，CUDA events 计 7 组×10 次调用，中位数取单次平均值。保存两种执行路径的 GPU、CUDA、PyTorch 和 Triton 版本及完整 Git SHA。

## 结果与结论

实际结果填入 [CSV 模板](results/benchmark-template.csv)。两个宽度还会改变 BLOCK 和总工作量。结合实际设备和配置解释差别；源码里少一个运算阶段不能证明设备延迟收益。GPU 数据均待测。
