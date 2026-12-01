
# AI Infra Learning 仓库维护规范

## 学习内容归档

- 把每日材料整理成结构化中文技术文档，保留关键英文术语。以课程摘要、可靠资料和实际实验为依据，避免直接复制聊天记录。
- 用初学者能跟上的例子解释底层机制，按需补齐 C++、Python、数学、操作系统和计算机体系结构。重要概念给出英文术语、中文解释、具体例子，必要时使用 Mermaid、ASCII 或 Markdown 表格。
- 对复杂代码说明关键函数、变量、内存访问和执行流程。通用内容放到 `knowledge-base/`，从课程文档添加相对路径链接。

## 每日课程八步

1. **Knowledge Framework**　知识体系和学习目标。
2. **Fundamentals**　底层原理和硬件机制。
3. **Prerequisites**　必要基础知识。
4. **Source Code Analysis**　源码解析。
5. **Project Practice**　开源项目实践。
6. **Experimental Research**　实验设计和性能分析。
7. **Research Extension**　研究拓展和后续技术。
8. **Assessment**　知识验收、研究问题和学习总结。

研究问题按 **Research Question → Hints → Reference Answer → Further Discussion → Experiment Design → Related Technologies** 展开。先展示问题，可用 Markdown `<details>` 折叠参考思路及答案。

## 代码和实验

- 先做简单、正确、可解释的朴素实现，再逐步优化。代码使用英文命名和适合初学者的注释。
- CUDA 代码应检查索引边界和 CUDA API 错误，保留正确性验证。Benchmark 尽量包含预热、重复测量、正确性检查和明确的统计方法。
- 提供依赖、环境、编译和运行说明。优先支持 Colab，并在可行时提供 CPU 或模拟器的验证方式。避免引入与课程无关的工程依赖。
- 区分理论估算、教学假设、CPU 测试、模拟器和真实 GPU 测量。未经真实 GPU 编译和运行的 CUDA 代码标记为 **GPU validation pending**。缺失的原始数据留空或填 Pending。禁止编造测试、实验日志和论文结论。
- 优先引用 NVIDIA、LLVM、MLIR、Triton、PyTorch 的官方文档及原始开源仓库。只对实际查阅过的资料作相应声明。采用自主实现，注明参考来源，避免大规模复制外部源码。
- 新实验优先使用 [实验报告模板](templates/experiment-report.md)。课程学习状态和实验验证状态分别维护。

## Git

- 修改前检查已有文件和 Git 状态，仅改与任务相关的内容。保留已有学习成果。
- 使用 Conventional Commits，优先通过独立分支和 Pull Request 提交。仅在获得明确授权且符合远程工作流时推送默认分支。
- 禁止 force push。不要提交 API Key、Token、密码、环境密钥、编译产物、大型模型权重和不必要的缓存。
- 如实报告本地提交、推送和 PR 的结果。
