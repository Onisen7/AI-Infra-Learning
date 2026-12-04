# Row-major 与 leading dimension

行优先布局中，元素 (row,col) 的偏移为 `row*ld+col`，ld 是以元素计的行起点距离。逻辑列数决定 col 的有效范围，物理行距决定下一行从哪里开始。FP32 的字节偏移等于元素偏移乘 4。

例如逻辑矩阵 2×3、ld=5，下标 0–2 与 5–7 存逻辑值，下标 3、4、8、9 可用于 padding。用不同 ld 的缓冲做同一个逐项算子时，三个地址分别计算。Cuda pitched API 如果返回字节 pitch，需要保持单位一致或明确转换成元素数。

二维 launch 常用 x 轴覆盖 col，y 轴覆盖 row。分别对 cols 与 rows 向上取整计算网格，再在 kernel 检查两维边界。测试时用不等高宽及哨兵行尾验证映射。

参见 [Day 10 实践](../../02-CUDA-Basics/Day10/README.md) 和 [CUDA SIMT 指南](https://docs.nvidia.com/cuda/cuda-programming-guide/02-basics/writing-cuda-kernels.html)。
