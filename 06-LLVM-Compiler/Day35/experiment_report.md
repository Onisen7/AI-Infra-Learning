# Day 35 · 编译端到端验收

## 问题与方法

按 [教程命令](README.md#5-project-practice) 检查表达式和条件式两种入口。先写手算结果，记录解析形态与 CFG。保存原始 IR、InstCombine 输出、验证状态及本机执行值。改缺失分隔符与未声明名字观察第一个失败点。

## 本地证据

Windows CPU、Python 3.12、llvmlite 0.49.0 / LLVM 22.1.0。三项阶段集成测试通过，普通式、两条路径与错例均执行检查。**Experiment Verified（CPU 功能）**。真实性能留待另测。[结果模板](results/review-template.csv)
