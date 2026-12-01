# Latency Hiding（延迟隐藏）

## 概念

一个 warp 等待数据时，调度器选择其他已经具备操作数和发射资源的 warp。

## 学习用途

能解释为啥需要足够的并行度，以及为啥达不到 100% 发射。

## 例子与 CUDA 联系

`Warp A 执行 load 后等待，warp B 在此期间运行不依赖该 load 的 add。`

调度可以靠多个 warp，也可利用同个 warp 内的独立指令。分析时可比较 occupancy 与 scoreboard stall。

## 常见误区

更多逻辑线程不会提升物理资源的驻留上限。若所有 warp 等同一个资源，切换也无事可做。

回到 [Day 1](../../01-GPU-Architecture/Day01/README.md) 或 [Day 2](../../01-GPU-Architecture/Day02/README.md)。
