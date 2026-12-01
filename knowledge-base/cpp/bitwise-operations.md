# Bitwise Operations（位运算）

## 概念

&、|、^、~、<<、>> 按位处理整数，可构造掩码和移位。

## 学习用途

读取 warp 掩码或推导 2 的幂时，位运算可以表达 lane 选择。

## 例子与 CUDA 联系

`unsigned mask = 1u << 5; bool active = (mask & (1u << 5)) != 0;`

该掩码只标记 lane 5。用无符号 32 位整数时要求移位量在 0–31。

## 常见误区

& 和 && 语义不同。索引 i 的 i & 31 等价于无符号 i % 32，只适用于这种 2 的幂模数。

回到 [Day 1](../../01-GPU-Architecture/Day01/README.md) 或 [Day 2](../../01-GPU-Architecture/Day02/README.md)。
