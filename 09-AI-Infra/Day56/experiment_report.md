# Day 56 · 路线总验收

按 [课程命令](README.md#5-project-practice) 复用已通过的 CPU 模型，核对 KV 分块、准入和前缀。再用真实本机 HTTP 回环验证 4 条合成流、8 个合成输出 token 与首段/结束先后。Windows、Python 3.12 的端到端集成测试通过。**Experiment Verified（CPU 模拟与回环协议）**。GPU validation pending，vLLM/SGLang 真实结果单独补测。用 [证据模板](results/acceptance-template.csv) 索引已有运行的原始结果。
