# Day 20 · SGEMM 参数搜索与形状族

在相同验收与计时口径下，用少量固定候选做逐形状的比较，观察最优配置怎样随 M、N、K 变化。当前 **GPU validation pending**。

## 1. Knowledge Framework

理解搜索空间、候选正确性、重复测量、标识配置的 workload key 与近似并列。能区分候选集内对照与对未测试形状的泛化。

### 学习时间安排

| 环节 | 时间 | 产出 |
|---|---:|---|
| 参数和形状分类 | 65 分钟 | 列出四个候选各自的资源 |
| 正确性与计时 | 75 分钟 | 固定输入、启动参数和事件窗口 |
| 上游源码 | 50 分钟 | 追踪模板参数与配置方式 |
| 搜索实作 | 95 分钟 | 生成完整候选表并排序 |
| 实验归因 | 80 分钟 | 对照次优结果与形状差别 |
| 验收 | 40 分钟 | 检查证据并解释一个胜出配置 |

必做 405 分钟（6 小时 45 分钟）。选做 40 分钟，改变运行顺序检查差异。

## 2. Fundamentals

每组形状运行同一组策略。tiled_8、tiled_16 调整共享 tile 边长。register_2、register_4 调整每线程输出行数。有效结果首先通过 CPU oracle，随后才进入排序。用中位设备时间作为该次运行的目标，同时保留第二快和差距作为重测依据。

| 形状 (M,N,K) | 目标 |
|---|---|
| 64,64,64 | 较小方阵与启动成本 |
| 127,251,65 | 三轴均有尾部 |
| 16,512,128 | M 较小，N 较长 |
| 256,256,256 | 较大方阵 |

建议把 M/N/K、数据类型、布局和 GPU 纳入结果标识。同形状改变 dtype、stride 或设备时，候选排序也可能改变。

## 3. Prerequisites

回看 [Day 16](../Day16/README.md) 和 [Day 17](../Day17/README.md) 的参数对子块覆盖的影响。对比 [Day 19](../Day19/README.md) 的算术强度和设备限制，解释为什么吞吐和延迟的排序只在同一形状下等价。

## 4. Source Code Analysis

阅读 [SGEMM_CUDA 的 autotuned kernel](https://github.com/siboehm/SGEMM_CUDA/blob/5a7dcc513d951ba764d51bc9d587b3163f3a894d/src/kernels/9_kernel_autotuned.cuh)，跟踪模板参数与 `__launch_bounds__`。本课 [sgemm_search.cu](examples/sgemm_search.cu) 复用已有 shared 与 register kernel，在外层按 shape 枚举。对照 [triton.autotune](https://triton-lang.org/main/python-api/generated/triton.autotune.html) 的 `configs` 与 `key` 概念。

## 5. Project Practice

先用 Python 测 [排序工具](examples/select_config.py)，测试输入为仅在测试内部构造的数值。真实运行遇到任何不正确候选会非零退出。只有 CUDA 进程成功写出完整 CSV 后，才运行筛选。GPU 需要 nvcc C++17 和 NVIDIA GPU，或使用 [Colab](experiments/day20_colab.ipynb)。

```bash
python -B -m unittest discover -s 04-Kernel-Optimization/Day20/tests -v
mkdir -p build/day20
nvcc -O3 -std=c++17 -lineinfo 04-Kernel-Optimization/Day20/examples/sgemm_search.cu -o build/day20/sgemm_search
./build/day20/sgemm_search --check
./build/day20/sgemm_search > build/day20/sgemm-search.csv && python -B 04-Kernel-Optimization/Day20/examples/select_config.py build/day20/sgemm-search.csv
```

## 6. Experimental Research

默认生成四种形状×四种配置，共 16 个测量行。按相同输入及事件口径重复采样，保存独立运行间的候选排名和差距。[实验报告](experiment_report.md) 说明如何使用次优对照以及保存完整原始结果。

## 7. Research Extension

扩大参数网格前估算编译与测量成本。若要做按 key 缓存，记录候选集、设备、编译选项和代码版本。用独立形状检验某个配置是否能迁移。

## 8. Assessment

验收条件为 Python 测试通过，独立答对八题中的六题，能写出一次收集到排序的命令与错误传播方式。

1. 默认测量共有多少行？
2. 比较同形状的配置时要保持哪些条件？
3. 一行是 NaN 是否参加排名？
4. 为什么完整表需要同时保留较慢候选？
5. 同一形状测到相同中位时间怎样排序？
6. 跨形状时可以只看绝对 ms 来选通用配置吗？
7. 新 GPU 能否直接沿用已有赢家？
8. 如何验证两项候选的接近差距？

<details>
<summary>参考答案</summary>

1. 16。
2. 设备、shape、输入、精度、计时口径和 GPU 运行环境。
3. 工具拒绝该表，先重跑并确认原因。
4. 替代项、排序稳定性与数据完整性都需要对照。
5. 当前工具按 mode 字符串排序，保留次优以便看到并列。
6. 应在各形状独立做对照，必要时按调用分布汇总。
7. 要重新测量，设备资源和吞吐上限可能变化。
8. 交叉重复并保留输出分布、设备状态和采样参数。

</details>

用 [研究题](research_questions.md) 和 [参考资料](references.md) 定义扩展实验。
