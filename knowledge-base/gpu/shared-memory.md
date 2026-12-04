# Shared Memory 与 Block Barrier

普通 CUDA kernel 的 `__shared__` 内存按线程块分配，常用于 tile、块内交换和重复读取。即便两个 block 使用相同的声明，各自的 tile 也是独立的。静态大小可写在声明内，动态大小在 kernel 启动的第三个配置参数中以字节指定。

## Producer–consumer 顺序

先找共享槽的写者，再找将读取它的线程。在块内合作时，各线程先填数据，执行同一 `__syncthreads()`，然后读其他线程的槽。检查最后一个部分块。越界线程可以向共享槽写零并参加同步，然后跳过全局写回。循环复用同一 tile 时，还要保护上一轮读取与下一轮覆盖之间的顺序。

以 B=128、FP32、每侧 halo 一个为例，占用 `(128+2)*4=520` B。全局尾部条件保护数组访问，共享槽始终完整初始化。采用更大的 tile 时再检查每块用量和可驻留块数。

## Bank 模型

标量 FP32 的简化模型用 `word_index % 32` 找 bank。同 bank 的不同字请求会冲突，同一个字的读取可以广播。若 row-major tile 的访问步长为 pitch，固定列时第 lane 个线程访问 `lane*pitch+col`。pitch=32 时 bank 相同，padding 到 33 时 bank 号分散。全局访问的 sector 模型见 [全局内存合并访问](global-memory-coalescing.md)。

## 快速检查

- 每个被读槽是否有写者？尾部与两侧 halo 是否初始化？
- Barrier 是否覆盖实际生产者和消费者？进入该 barrier 的分支在块内是否一致？
- 是否有循环覆盖旧数据，或不经同步地跨块共享状态？
- 在每条独立 warp 访存指令中，哪些不同字映射到同 bank？

参见 [Day 4 课程](../../01-GPU-Architecture/Day04/README.md) 和 [CUDA Programming Guide](https://docs.nvidia.com/cuda/cuda-programming-guide/02-basics/writing-cuda-kernels.html)。
