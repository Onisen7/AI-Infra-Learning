# Register、ALU 与 Memory

## 概念

Register 存放执行单元直接使用的状态，ALU 对操作数进行算术或逻辑运算，Memory 保存更大规模的数据。

## 学习用途

分析寄存器复用、内存访问以及溢出对性能的影响。

## 例子与 CUDA 联系

`执行 c[i]=a[i]+b[i] 时，典型过程是 load 两个值、在执行通道相加、store 结果。`

CUDA 编译器会做寄存器分配。活跃值太多时可能产生 local-memory spill，再经缓存或更低层内存读写。

## 常见误区

CUDA 的 local memory 指线程私有的地址空间，名称不代表片上的低延迟存储。

回到 [Day 1](../../01-GPU-Architecture/Day01/README.md) 或 [Day 2](../../01-GPU-Architecture/Day02/README.md)。
