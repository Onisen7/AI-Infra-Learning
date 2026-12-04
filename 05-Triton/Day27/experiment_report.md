# Day 27 · Autotune 实验

## 问题与环境

当 size 改变时，自动选择和独立采样会给出什么配置？记录 NVIDIA GPU、PyTorch、Triton、CUDA、Git SHA、编译缓存状态。当前 **GPU validation pending**。

## 方法

按 [主课命令](README.md#5-project-practice) 对拍 N=1、257、513，引入尾部与输出 guard。正式 N=4,099、1,048,579，每种比较 (BLOCK,warps)=(128,4),(256,4),(512,4),(512,8)。自动路径的首次调用用同步边界包住墙钟，初始化和分配在窗口外，该值可能包含编译、选择和 GPU 工作。自动选择完成后以及每个固定候选，均先预热 5 次，再测 7 组×10 次 CUDA events，取单次中位。固定候选无首次 autotune 时间。

重跑时区分同进程已选 key、新长度和新进程的编译缓存。多次真实运行后，比较自动选择和计时差距。接近时保持证据不足的判断。

## 结果

[CSV 模板](results/benchmark-template.csv) 中自动路径的配置只有在真实运行后才知道。待测字段留空。
