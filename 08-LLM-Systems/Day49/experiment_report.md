# Day 49 · KV Cache 数值与字节

在 [主课命令](README.md#5-project-practice) 下，本机比较每个位置的 cached 与完整前缀输出，检查 B=2、超上下文及显式字节统计。Windows CPU、Python 3.12、PyTorch 2.15.0+cpu 三项通过。**Experiment Verified（CPU 功能）**。字节是 K/V 张量有效负载，不含分配器、模型与拼接时的临时占用。[模板](results/cache-template.csv)
