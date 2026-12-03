# 学习与实验进度

本页由 [progress.json](progress.json) 生成。更新状态使用项目 Skill 的进度工具。

已生成 **5/56**，已归档 **2/56**，学习者已确认完成 **1/56（约 1.79%）**。

| 课程 | 课程状态 | 个人学习 | 依据 |
|---|---|---|---|
| [Day 1](<01-GPU-Architecture/Day01/README.md>) | Archived | Completed | 学习者确认。[归档 PR](https://github.com/Onisen7/AI-Infra-Learning/pull/1) · `332cb98` |
| [Day 2](<01-GPU-Architecture/Day02/README.md>) | Archived | In Progress | 课程已生成，学习者尚未确认全部完成。[归档 PR](https://github.com/Onisen7/AI-Infra-Learning/pull/1) · `332cb98` |
| [Day 3](<01-GPU-Architecture/Day03/README.md>) | Generated | Pending | — |
| [Day 4](<01-GPU-Architecture/Day04/README.md>) | Generated | Pending | — |
| [Day 5](<01-GPU-Architecture/Day05/README.md>) | Generated | Pending | — |
| 其余日期 | Planned | Pending | [学习路线](ROADMAP.md) |

## 实验验证

| 课程 | 范围 | 状态 | 证据 |
|---|---|---|---|
| Day 1 | unspecified | Experiment Pending | 学习者的原始实验结果尚未提供。 [报告](<01-GPU-Architecture/Day01/experiment_report.md>) |
| Day 1 | cpu | Experiment Verified | C++ 和 NumPy 示例通过，PyTorch 的 6 个默认规模均通过输出验证。 [报告](<01-GPU-Architecture/Day01/experiment_report.md>) |
| Day 1 | gpu | Experiment Pending · GPU validation pending | CUDA C++ 和 PyTorch CUDA 实机运行与测量待执行。 [报告](<01-GPU-Architecture/Day01/experiment_report.md>) |
| Day 2 | simulator | Experiment Verified | Map、Zip 加法与乘法、ReLU 均通过，覆盖长度 1、32、37、65。 [报告](<01-GPU-Architecture/Day02/experiment_report.md>) |
| Day 2 | gpu | Experiment Pending · GPU validation pending | CUDA C++、Numba 实机运行及 Block Size 测量待执行。 [报告](<01-GPU-Architecture/Day02/experiment_report.md>) |
| Day 3 | cpu | Experiment Verified | 6 项 CPU 模型与索引对拍测试通过。 [报告](<01-GPU-Architecture/Day03/experiment_report.md>) |
| Day 3 | gpu | Experiment Pending · GPU validation pending | CUDA 编译、正确性、CUDA Events 计时与 Nsight Compute 计数待执行。 [报告](<01-GPU-Architecture/Day03/experiment_report.md>) |
| Day 4 | cpu | Experiment Verified | 8 项 CPU 测试通过，覆盖 stencil 边界与 bank 模型。 [报告](<01-GPU-Architecture/Day04/experiment_report.md>) |
| Day 4 | gpu | Experiment Pending · GPU validation pending | CUDA 编译、实机对拍、Compute Sanitizer 与事件计时待执行。 [报告](<01-GPU-Architecture/Day04/experiment_report.md>) |
| Day 5 | cpu | Experiment Verified | 8 项 CPU 单元测试通过，覆盖任务重排、边界和分歧模型。 [报告](<01-GPU-Architecture/Day05/experiment_report.md>) |
| Day 5 | gpu | Experiment Pending · GPU validation pending | CUDA 编译、实机对拍、CUDA Events、反汇编和 profiler 待执行。 [报告](<01-GPU-Architecture/Day05/experiment_report.md>) |
