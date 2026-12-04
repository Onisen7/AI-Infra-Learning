# Day 19 · Roofline 验证实验

## 问题与方法

同 shape 下比较 tiled_16 和 register_4，验证优化是否提高测得的算术强度或利用率。先按 [Day 17](../Day17/README.md#5-project-practice) 运行正确性和普通时间。保存完整 NVIDIA GPU、驱动、Toolkit、工具版本、Git SHA、工作频率及精度声明。当前 **GPU validation pending**。

## GPU 采集

查看工具已支持的 sections 和 metrics。下例用 kernel 名筛选第一个 register kernel 的正确性小样，让流程容易验证。正式对照改用默认 benchmark (不传 `--check`)，用筛选及 `--launch-skip`/ `--launch-count` 定位同一模板和目标 shape。必须核对报告中真实捕获的 shape。

```bash
ncu --list-sections
ncu --query-metrics
ncu --section SpeedOfLight_RooflineChart --kernel-name 'regex:.*sgemm_register_rows.*' --launch-count 1 -o build/day17/register-roofline ./build/day17/sgemm_register --check
```

如 profiler 权限或计数器不可用，保存真实错误及设备时间，流量列保留 Pending。选择 DRAM 和 L2 各自的读写统计项，根据本设备工具输出确认单位。重复回放产生的数据与时间需要注明，和普通 benchmark 的 event time 分开保存。实际算力和带宽从所用硬件和精度配置获取，教学输入固定为 10000 GFLOP/s、400 GB/s。

## 结果与结论

按 [结果模板](results/roofline-template.csv) 记录 DRAM 和 L2 的流量、计算、速率以及原始证据。理想字节只归入模型行。若数据与理论不符，优先核对 FLOP 定义、工作次数、带宽界面和时间区间。
