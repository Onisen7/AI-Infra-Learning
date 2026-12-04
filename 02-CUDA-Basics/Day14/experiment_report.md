# Day 14 · Phase 2 验收报告

## 问题与假设

按统一流程重跑 Phase 2 后，前六课既有正确性用例应该稳定通过。如果改变硬件或环境，性能可能变化。结果应可以从命令、版本和日志定位。

## 环境与证据

| 项目 | 值 |
|---|---|
| 课程来源和完整 Git SHA | Pending |
| OS、Python、GPU、driver、nvcc | Pending |
| CPU / GPU 日志 | Pending |
| 实验状态 | GPU validation pending |

## 操作步骤

1. 按 [验收命令](README.md#5-project-practice) 分别重跑 CPU 和 GPU。保存完整输出，出现失败保留命令、退出码和失败前的输出。
2. 选择课程中已有的 benchmark，保存每一轮 CSV。下例在 Linux 或 Colab checkout 的仓库根目录执行，前置条件为刚执行统一 `--gpu`。Windows 可执行文件名带 `.exe`。
3. 根据 Day 13 的 [时间线说明](../Day13/experiment_report.md#方法) 另外捕获设备活动。只有确认设备区间交叠才能记录相应结论。

```bash
./build/day14/day13_stream_pipeline > build/day14/day13-run-a.csv
./build/day14/day13_stream_pipeline > build/day14/day13-run-b.csv
nsys profile --trace=cuda -o build/day14/day13-trace ./build/day14/day13_stream_pipeline
```

可选的内存工具验收需安装 Compute Sanitizer，并使用 `--error-exitcode 1` 将检测结果传给调用方。单独保存该工具日志，保持正常 benchmark 独立。

```bash
compute-sanitizer --tool memcheck --error-exitcode 1 ./build/day14/day11_transpose --check
```

## 结果与结论

按项目填写 [结果模板](results/acceptance-template.csv)。延迟比较保存日常运行的原始 CSV，记录属同一 GPU 或不同设备的情况。复盘以“具体输入 → 通过的检查 → 证据路径”表述。GPU 日志和测量列留为 Pending。
