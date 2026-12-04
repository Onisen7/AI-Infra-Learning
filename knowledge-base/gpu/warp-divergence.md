# Warp 分歧与谓词化

## 概念

Warp 分歧发生于同一 warp 的活跃线程在动态控制流点选择不同路径。不同指令由对应的 lane 执行。不同 warp 各自选择不同路径时，只有各自内部的条件分布决定是否发生这次 warp 内分歧。

## 为什么学习

相同数量的任务可以因 warp 内任务分布不同而产生不同的 warp 级执行开销。诊断时先区分混合路径、末块有效 lane 不足、经谓词禁用的 lane，以及 warp 资源受限造成的低占用率。它们对应不同的改进方法。

## 例子

令 32 个 lane 一半为 L、另一半为 R。假设两路径各耗 C 个单位，仅计两段路径体，则有用 lane-slot 为 32C，路径槽位共 64C，比例为 50%。若相同任务重新编排到两个条件一致的 warp，单个完整 warp 的路径槽位利用率为 100%。实际计时还受访存布局、分支开销、占用率与路径成本影响。

编译器可能选用带谓词的指令，也可能用值选择代替短分支。PTX 中可看 `selp` 或由 `@%p` 修饰的指令，最终在目标架构 SASS 中核对实际生成的控制流。写出源码推断后再观察编译结果。

## 与邻近主题的关系

- 重排任务可以让同类路径集中，也会增加打包或恢复顺序开销。确认 [全局内存合并访问](global-memory-coalescing.md) 和正确性没有被破坏。
- 独立线程调度仍需遵守 warp 或 block 的同步原语约束。见 [Shared Memory 与 barrier](shared-memory.md)。
- 关联 [Day 5 的可重复实验](../../01-GPU-Architecture/Day05/README.md) 和 [官方控制流说明](https://docs.nvidia.com/cuda/cuda-c-best-practices-guide/index.html#control-flow-instructions)。
