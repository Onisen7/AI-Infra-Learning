# Day 13 · 参考资料

- [CUDA Best Practices Guide · Asynchronous and Overlapping Transfers with Computation](https://docs.nvidia.com/cuda/cuda-c-best-practices-guide/index.html#asynchronous-and-overlapping-transfers-with-computation) 介绍 copy/compute 并行条件、stream 与 `asyncEngineCount`。
- [CUDA Runtime API · API synchronization behavior（12.5.1）](https://docs.nvidia.com/cuda/archive/12.5.1/cuda-runtime-api/api-sync-behavior.html) 区分不同 host buffer 与拷贝方向的同步条件，说明 pageable 传输可能有暂存。
- [CUDA Programming Guide · Asynchronous Execution](https://docs.nvidia.com/cuda/cuda-programming-guide/02-basics/asynchronous-execution.html) 用流顺序和同步 API 解释异步提交与设备依赖。
- [NVIDIA CUDA Samples · simpleStreams.cu](https://github.com/NVIDIA/cuda-samples/blob/5443602d89ed99aede2e4b7bf329daddeadb320e/cpp/0_Introduction/simpleStreams/simpleStreams.cu) 用于阅读分块偏移和 stream 提交。本课示例为独立实现。
