# Array（数组）

## 概念

同类型元素按下标排列。连续数组的第 i 个元素位于起始地址加 i × sizeof(T) 的位置。

## 学习用途

线程映射、访存合并与边界检查都依赖布局。

## 例子与 CUDA 联系

`float a[3] = {2, 4, 6}; float x = a[1];`

x 为 4，FP32 每元素 4 B 时偏移 4 B。CUDA 中让相邻线程访问相邻元素，常能减少内存事务。

## 常见误区

C 风格数组索引无自动越界检查，函数形参中的裸指针不记长度。

回到 [Day 1](../../01-GPU-Architecture/Day01/README.md) 或 [Day 2](../../01-GPU-Architecture/Day02/README.md)。
