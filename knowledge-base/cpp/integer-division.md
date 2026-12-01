# Integer Division（整数除法）

## 概念

C++ 有符号整数除法向零截断，正整数除法的结果等于向下取整。取余可判断是否有剩余。

## 学习用途

计算 Grid Size、Warp ID 和 Lane ID 都用到商和余数。

## 例子与 CUDA 联系

`unsigned blocks = n / threads + (n % threads != 0);`

threads 必须大于 0。n=65、threads=32，结果为 3。这个写法避免 n+threads-1 的加法溢出。

## 常见误区

N 为 0 时计算结果是 0，此时直接跳过 kernel 启动。Python 的 // 对负数向下取整，和 C++ 不同。

回到 [Day 1](../../01-GPU-Architecture/Day01/README.md) 或 [Day 2](../../01-GPU-Architecture/Day02/README.md)。
