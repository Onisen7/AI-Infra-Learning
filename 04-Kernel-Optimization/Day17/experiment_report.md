# Day 17 · Register Tiling 实验

## 问题与假设

在增加每线程累加器时尝试重用 B，并观察寄存器数、spill 与横跨多行的输出布局。对照组保留 Day 16 和当前固定 block 形状的 register_1。GPU 实测结论为 Pending。

## 环境

记录 GPU、compute capability、驱动、nvcc、编译参数及 Git SHA。当前 **GPU validation pending**。

## 方法

1. 用 [主课命令](README.md#5-project-practice) 跑 CPU 模型和 `--check`，保留 33×17×9 的三方向尾部证据。
2. 用相同固定输入、double 参考和事件计时测试 tiled_16 与 register_1/2/4。预热 5 次，7 组×10 次 kernel，第 4 个有序单次时间为中位数。拷贝和资源建立在窗口外。
3. 从 `ptxas.txt` 找 `sgemm_register_rows` 各模板特化对应的 used registers、spill stores、spill loads。保留目标 SM 和符号映射。若额外指定目标架构，对所有对照使用同一参数。
4. 资源数字和性能按相同 mode 对齐。R 同时改变一个 block 输出的覆盖面积，不能把差值都归于 B 的寄存器复用。

## 数据与结论

结果和正确性输入见 [模板](results/benchmark-template.csv)。编译器资源可另附原始日志链接。GPU、寄存器数、spill 和 latency 均需实际验证后填写。
