# Streaming Multiprocessor（SM）

## 概念

SM 组织 warp 调度器、执行管线、寄存器和片上存储等资源。普通 CUDA block 的所有线程在一个 SM 上执行。

## 学习用途

用单个 SM 的资源上限估算可并存的块和 warp。

## 例子与 CUDA 联系

`理想化例子中，若上限为每 SM 2048 线程，128 线程块仅按线程预算最多驻留 16 个。`

实际 GPU 的 block slot、寄存器和 shared memory 等限制可能进一步降低驻留数。

## 常见误区

一个 SM 可以驻留多个块，并可依次执行更多块。不要把 block 数量当作 SM 数量。

回到 [Day 1](../../01-GPU-Architecture/Day01/README.md) 或 [Day 2](../../01-GPU-Architecture/Day02/README.md)。
