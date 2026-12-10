# Day 55 · 服务对照与尾延迟

按 [命令](README.md#5-project-practice) 先跑合成回环服务。Python 3.12 三项 CPU 测试通过，其中一个经过真实本地 HTTP 和流式解析，验证 4 条成功请求、共 8 个合成输出 token 与计数汇总。**Experiment Verified（CPU 回环协议）**。合成服务不执行模型，GPU validation pending。对照数据在真实环境执行后填写。[结果模板](results/serving-template.csv)
