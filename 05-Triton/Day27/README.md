# Day 27 · Triton Autotune 与配置 Key

用 Triton `autotune` 为相同向量加试不同 block 和 warp 数。区分首次选择的墙钟与缓存命中后的设备计时。当前 **GPU validation pending**。

## 1. Knowledge Framework

理解候选配置、key、自动计时、编译和复用。能验证每个候选的正确性，复算不同 BLOCK 的 grid，并解释自动选择结果与单独对比可能不同。

### 学习时间安排

| 环节 | 时间 | 产出 |
|---|---:|---|
| 配置与 key | 70 分钟 | 画出 shape 变化时的搜索状态 |
| 首次与稳态测量 | 75 分钟 | 明确两种时钟范围 |
| 上游实现 | 55 分钟 | 追踪候选评测、复用和选中状态 |
| 实作与验证 | 95 分钟 | 对拍自动及固定配置 |
| 性能分析 | 75 分钟 | 对照 block 与 warps |
| 验收 | 35 分钟 | 完成八题和扩展研究 |

必做 405 分钟（6 小时 45 分钟）。选做 45 分钟，比较重复新进程与已有运行缓存。

## 2. Fundamentals

`triton.Config` 提供编译期 BLOCK 和 `num_warps`。以 `key=["size"]` 让长度变化触发该参数的重新检查与选型。每个候选必须用自己的 BLOCK 推算 grid。对 size=513，BLOCK=128、256、512 分别需要 5、3、2 个 program。

自动调参会为同一 key 反复执行 kernel。如果 kernel 累加输出、使用原子操作或修改输入，调参可能影响观测。此例为覆盖式写回，所有候选都应输出同一结果。教学 CPU key 模型不模拟真实 GPU 计时、完整缓存 key 或具体版本的并列决策。

## 3. Prerequisites

复习 [Day 20 的候选搜索](../../04-Kernel-Optimization/Day20/README.md) 与 [Day 22 的掩码和块](../Day22/README.md)。一个 Triton program 使用多少 warps 和处理多少元素是不同参数。

## 4. Source Code Analysis

阅读 [triton.autotune 文档](https://triton-lang.org/main/python-api/generated/triton.autotune.html) 和 [Autotuner 运行时实现](https://github.com/triton-lang/triton/blob/main/python/triton/runtime/autotuner.py)，定位选中后写入的 `best_config`。本课 [autotune_add.py](examples/autotune_add.py) 读取该字段用于观测，固定路径与自动路径共用一个 JIT helper。

## 5. Project Practice

运行 [CPU key 模型](examples/key_model.py) 和测试，再在 [Triton GPU 环境](../Day22/README.md#5-project-practice) 或 [Colab](experiments/day27_colab.ipynb) 检查每个固定配置与自选输出。记录当前 Triton 版本，便于对照运行时属性。

```bash
python -B 05-Triton/Day27/examples/key_model.py
python -B -m unittest discover -s 05-Triton/Day27/tests -v
mkdir -p build/day27
python -B 05-Triton/Day27/examples/autotune_add.py --check
python -B 05-Triton/Day27/examples/autotune_add.py > build/day27/autotune.csv
```

## 6. Experimental Research

分别记录 4,099 和 1,048,579 个元素的首次调用与稳态延迟，比较相同候选集合的单独测量和自动选择。[实验报告](experiment_report.md) 给出状态与条件。

## 7. Research Extension

对 shape 多、调用低频的场景讨论固定启发式或 shape buckets。量化首次调参开销需要多少同形状重复调用才能摊薄。额外 key 可考虑 dtype、布局 metadata 或算法分支，但每个条件都要有实验依据。

## 8. Assessment

验收条件为三个 CPU 测试通过，八题答对至少六题，能说明一次首调用和一次普通稳态结果。

1. key 当前包含什么？
2. BLOCK 变化为什么要重算 grid？
3. num_warps 和 BLOCK 是否表示同一个量？
4. 第一次 wall timing 包含什么？
5. 为什么逐候选校验仍必要？
6. 如果 kernel 累加到 output，多候选执行有什么副作用？
7. 自动选择与自己的中位数排序会始终一致吗？
8. 缓存命中后如何分开量化稳态时间？

<details>
<summary>参考答案</summary>

1. 参数名 size，Triton 运行时还可能纳入适用的内部条件。
2. 每个 program 的覆盖长度被改变。
3. 一个是执行资源，一个是逻辑元素数。
4. 首次调用可能包含编译、运行时加载、候选搜索和最终等待。
5. 快配置仍需满足正确性与边界。
6. 会重复累加，需声明状态初始化或 reset/restore 策略。
7. 两套基准的采样、环境和噪声可造成不同结果。
8. 在首次调用结束后预热，使用 CUDA events 记录中位设备时间。

</details>

参见 [研究题](research_questions.md) 与 [参考资料](references.md)。
