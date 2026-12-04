
# Global Memory Coalescing（全局内存合并访问）

## 概念

同一个 warp 执行一条全局加载或存储指令时，GPU 将活跃 lane 的地址合并成服务该请求所需的访问单元。以 NVIDIA 指南中 compute capability 6.0 及以上的常见 FP32 模型为例，以对齐的 32 B 扇区分析请求。数据是否命中 L1/L2 决定后续流量。

## 为什么学习

同一个算子可以执行等量的算术，却因线程与地址映射不同而产生不同的请求开销。分析时固定一个 warp、一条访存指令，再检查跨 lane 的地址差。

## 计算例子

起始地址 32 B 对齐，FP32 元素占 4 B。32 个 lane 连续访问会覆盖扇区 0–3。所有地址偏移 4 B 后，地址跨扇区 0–4。跨步 2 时 lane 访问第 0、2、4 … 62 个元素，覆盖扇区 0–7。不同 lane 访问同一地址时，可按唯一地址集合计算所覆盖的扇区。

若矩阵按 row-major 存储，偏移为 `row * leading_dimension + col`。相邻 lane 改变列通常连续。相邻 lane 改变行则相差 `leading_dimension` 个元素。这个差值由实际存储跨度决定。

## 与 CUDA 及编译器的关系

CUDA 线程映射、Triton program 内的 layout、编译器的 tile 布局与向量化都会改变 lane 的访问模式。挪动索引后先检查正确性，再用 profiler 比较扇区请求及实际显存读写。有效逻辑带宽的单位和口径见 [内存带宽](memory-bandwidth.md)。

## 常见误区

- 合并访问由活跃 lane 覆盖的地址决定。一个线程连续多次访问仍需分别看每条指令中的跨 lane 地址。
- 同一个扇区可能被多个 warp 请求并在缓存命中。单请求的扇区数不能直接映射为 DRAM 流量或耗时。
- 全局内存合并和共享内存 bank conflict 是不同资源层级，应分别测量。

用 [Day 3 CPU 模型](../../01-GPU-Architecture/Day03/examples/memory_model.py) 验证地址计算。另见 [CUDA C++ Best Practices Guide](https://docs.nvidia.com/cuda/cuda-c-best-practices-guide/index.html#coalesced-access-to-global-memory)。
