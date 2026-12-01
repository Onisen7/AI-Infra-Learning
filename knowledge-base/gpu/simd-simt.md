# SIMD 与 SIMT

## 概念

SIMD 的指令对向量 lane 运算。SIMT 在程序层面暴露多个有各自状态的标量线程，硬件按 warp 组织发射。

## 学习用途

区分编译器给 CPU 生成向量指令和给 GPU 组织线程的方式。

## 例子与 CUDA 联系

`例如 SIMD 指令一次加 8 个 FP32 元素，CUDA kernel 则写每线程 c[i] = a[i] + b[i]。`

相邻 CUDA 线程组成 warp，分支可能令部分 lane 暂时不参与对应路径。

## 常见误区

SIMT 不保证 warp 内线程永远锁步。在需要通信或顺序的地方，按 CUDA 同步规则编写。

回到 [Day 1](../../01-GPU-Architecture/Day01/README.md) 或 [Day 2](../../01-GPU-Architecture/Day02/README.md)。
