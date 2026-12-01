# Pointer（指针）

## 概念

指针保存某个对象的地址，解引用会访问该地址指向的对象。

## 学习用途

CUDA kernel 通过指针接收缓冲区。

## 例子与 CUDA 联系

`int value = 7; int* p = &value; *p = 9;`

此后 value 为 9。CUDA 中 cudaMalloc 为设备数组返回地址，kernel 可用相应指针索引。

## 常见误区

指针不携带长度。由 cudaMalloc 得到的普通设备地址不能在主机端直接解引用。

回到 [Day 1](../../01-GPU-Architecture/Day01/README.md) 或 [Day 2](../../01-GPU-Architecture/Day02/README.md)。
