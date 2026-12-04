# Day 20 · SGEMM 小规模参数搜索

## 问题与假设

较小方阵、宽矩形和带三个尾部的矩阵可能偏好不同配置。测量各自完整候选集，并验证每组运行前通过双精度 reference。当前 **GPU validation pending**。

## 环境与流程

记录 GPU、driver、compute capability、CUDA Toolkit、nvcc 参数、Git SHA 以及输入维度。按 [主课](README.md#5-project-practice) 编译并运行。候选各自使用相同的 5 次预热及 7×10 次 CUDA events 聚合，测量窗口只计计算。

建议保存至少两次独立完整运行，并保留排序结果。一次排序使用一个通过验证的完整表。改运行顺序时维护候选清单与标识，保留原始输入输出。排序值接近时记录两个配置的中位时间和波动，等待更多证据再判断稳定性。

## 结果

[CSV 模板](results/benchmark-template.csv) 保留四组×四候选的预定配置。所填实际时间、吞吐与误差来自 GPU 进程输出。选择配置时将排名与 `ptxas`、tile 利用率等证据对照。结果未采集时均为 Pending。
