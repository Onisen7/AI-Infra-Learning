
# 56 天学习路线

每天约 6–8 小时。先运行最小示例，再解释行为、修改一项条件并记录结果。跟不上时可以延后或替换任务。课程计划和 [完成进度](PROGRESS.md) 分别记录。

## Phase 1 · Day 1–7 · GPU Architecture 与 CUDA Programming Model

| Day | 主题 | 必做实践 | 进阶选做 |
|---|---|---|---|
| 1 | CPU vs GPU | 完成 Vector Add 学习，解释三类计时 | 扫描尺寸并比较量级 |
| 2 | CUDA 线程调度 | 用索引和 Map、Zip、ReLU 验证尾部边界 | 解释 Block Size 与 Occupancy 曲线 |
| 3 | 全局内存与合并访问 | 实现连续访问和跨步访问版本 | 用 profiler 观察内存事务 |
| 4 | Shared Memory 与 barrier | 写块内交换并检查边界 | 比较 bank conflict 与 padding |
| 5 | Warp 分歧 | 构造同路径与分歧输入，保持结果相同 | 检查编译器是否生成谓词指令 |
| 6 | Reduction 基础 | 对照 CPU 求和，覆盖奇数长度 | 比较顺序与树形归约的误差 |
| 7 | GPU-Puzzles 小结 | 写出索引、同步和带宽的复盘 | 用 profiler 解释一个瓶颈 |

验收要求包括能手算索引、解释线程协作范围，并给出至少一个有边界测试的 kernel 或等价模拟器实现。

## Phase 2 · Day 8–14 · CUDA Kernel Development

| Day | 主题 | 必做实践 | 进阶选做 |
|---|---|---|---|
| 8 | LeetGPU 入门与测试 | 提交 Vector Add，比较 CPU 参考值 | 记录不同规模的启动开销 |
| 9 | CUDA 错误模型 | 编写 H2D、执行、D2H 最小程序 | 对照同步和异步错误出现位置 |
| 10 | 二维索引 | 用 CUDATutorial 思路实现矩阵逐元素运算 | 加入不同宽高及尾块 |
| 11 | Naive transpose | 测试矩形矩阵和不同 Block Size | 比较读连续和写连续 |
| 12 | 块内归约 | 用共享内存完成两段求和 | 比较 warp shuffle |
| 13 | 流与异步传输 | 写出同步基线和 stream 时间线 | 比较 pinned memory 与 pageable memory |
| 14 | Kernel 验收 | 重跑正确性用例与可复现实验 | 用 profiler 解释一个时间线 |

验收要求包括用 CPU 参考值验证逐元素和聚合算子，能够定位启动或同步错误并写清命令。

## Phase 3 · Day 15–21 · High-performance Kernel Optimization

| Day | 主题 | 必做实践 | 进阶选做 |
|---|---|---|---|
| 15 | SGEMM 基线 | 写朴素 FP32 GEMM 与 CPU 对拍 | 用 cuBLAS 作为参考 |
| 16 | Tiling 与数据复用 | 用 shared memory 实现分块 GEMM | 估算每个 tile 的访存量 |
| 17 | Register tiling | 每线程多输出，比较基线 | 跟踪寄存器数和 spill |
| 18 | 合并访问和对齐 | 分析访存模式与 stride | 尝试向量化加载 |
| 19 | Roofline 与 profiling | 估算强度并对照可用的硬件指标 | 区分 L2 与 DRAM 层次 |
| 20 | 参数搜索 | 扫描少量 tile 配置并验证正确性 | 加入不同尺寸的形状族 |
| 21 | SGEMM/LeetCUDA 小结 | 解释优化前后的变化和适用条件 | 依据 profiler 选择下一项优化 |

验收要求包括提供基线、优化实现、正确性对照、计时边界和可复现配置。

## Phase 4 · Day 22–28 · Triton 与 Operator Fusion

| Day | 主题 | 必做实践 | 进阶选做 |
|---|---|---|---|
| 22 | Program ID 与 mask | 跑通 Triton-Puzzles 的逐元素练习 | 比较不同 BLOCK_SIZE |
| 23 | Stride 与布局 | 验证矩形及转置输入 | 比较同一数据的不同布局 |
| 24 | Reduction 与广播 | 实现有尾部 mask 的行归约 | 分析精度和归约顺序 |
| 25 | Softmax | 减最大值并与 PyTorch 对拍 | 检查大行和低精度 |
| 26 | 算子融合 | 比较逐元素链的融合与分离版本 | 检查中间流量和编译代码 |
| 27 | Triton autotune | 确定输入 key，比较候选配置 | 比较冷启动与缓存后的耗时 |
| 28 | Triton-Puzzles 小结 | 写融合实验报告 | 对比一个 CUDA C++ 实现 |

验收要求包括验证尾部、精度和形状变化，对融合的收益或退化给出证据。

## Phase 5–8 · Day 29–56

| 阶段 | 天数与实践 | 必做与验收 | 进阶选做 |
|---|---|---|---|
| 5 | 29–31 解析与 AST，32–34 LLVM IR 与控制流，35 Kaleidoscope 复盘 | 从表达式生成 IR，运行 verifier 并验证控制流输出 | 比较优化前后的 IR 和 JIT |
| 6 | 36–38 MLIR Toy 与 dialect，39–40 lowering，41–42 TVM 与 Mini Tensor Compiler | 跟踪一次 dialect lowering，验证小型张量表达式的数值结果并解释 schedule | 为两个形状搜索最优候选 |
| 7 | 43–45 PyTorch 与注意力，46–48 nanoGPT，49 训练和推理复盘 | 在可用环境跑通小模型，解释注意力、损失和 KV Cache 形状 | 观察显存与序列长度的关系 |
| 8 | 50–52 vLLM，53–55 SGLang 和服务压测，56 总结 | 记录请求负载、吞吐量、首 token 延迟和尾延迟，并说明环境 | 比较连续批处理及不同负载下的延迟分布 |
