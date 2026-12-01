---
name: ai-infra-learning
description: Generate and advance daily research-oriented GPU architecture, CUDA, kernel optimization, Triton, AI compiler and AI infrastructure courses; perform source analysis, experiments, paper reviews, learning assessment, progress tracking and GitHub archival. Use for AI-Infra-Learning tasks, including next, day, complete, review, research, experiment, debug, paper, weekly, status and audit.
---

# AI Infra Research Learning

以仓库根目录为工作位置。先读 `AGENTS.md`、`README.md`、`ROADMAP.md` 和 `PROGRESS.md`，以 `progress.json` 为状态源。按需要读相关课程、上课日的实验、现有脚本和模板。用户每天约有 6–8 小时，从 GPU/CUDA 项目入手，按需补齐编程、体系结构和数学。中文讲授并保留重要英文术语。优先用本地 CPU 或模拟器验证逻辑，用 Colab、Kaggle、LeetGPU 或云 GPU 做实机验证。

## 路由

显式调用 `$ai-infra-learning` 且无任务参数时进入 **next**。隐式匹配时按用户实际请求选择模式。

| 模式 | 执行范围 |
|---|---|
| `next` | 生成下一日尚未生成的课程。入口、代码、研究题、验证与状态更新一并交付，每次推进一天。 |
| `day N` | 查询指定日期。已有课程或同课 PR 时返回入口和验证状态。仅在两者均不存在时生成。 |
| `complete [day N]` | 将用户明确确认的唯一日期标为 Completed。省略日期时使用明确的当前学习日期；多个候选时询问。实验状态独立。 |
| `review [day N]` | 复习核心概念，给出概念图、薄弱点检查、测验与解析。默认只读。 |
| `research <topic>` | 查证并研究指定主题，归档到已有知识库或合适的专题目录，按授权创建 PR。 |
| `experiment` | 分析真实数据并保留原始记录。缺少数据时提供实验计划与操作方法，真实测量为 Pending。 |
| `debug` | 重现并解释练习代码的根因，局部修复和执行可用测试。 |
| `paper <title / URL / arXiv ID>` | 查证原始来源，按论文模板精读，区分原文主张和自己的判断。 |
| `weekly [周次]` | 检查指定周或当前周的学习证据，交付复盘、综合测验与下阶段建议。 |
| `status` | 只读报告已生成、已归档和已确认完成数量，待执行及已验证实验、阶段、未合并 PR、下一课与优先事项。 |
| `audit` | 只读审查技术、代码、复现、重复内容、链接和学习依赖。明确要求修复时才改动相关文件。 |

## 推进每日课程

1. 检查当前工作区、最新可用的默认分支、其他相关分支和开放 PR。对已合并而进度仍为 Generated 或 Reviewed 的相关前置课程，核实对应 PR 的合并证据，并在本次授权的状态更新中同步归档。按 [GitHub 归档](references/github.md) 从课程文件识别远程占用的日期，用 `scripts/get_next_day.py` 获取实际下一课；`day N` 加 `--day N`。对应课程已经存在或有开放 PR 时复用。对 next，跳过其他分支已占用的日期；若下一候选依赖未合并内容，先使用该内容核对前置，报告依赖。
2. 以 ROADMAP 为课程范围，链接前置课和知识库。前一日未获学习完成确认时，列出尚待完成的前置练习，之后仍可生成资料。课时安排和八步教学见 [教学与验收](references/teaching.md)。已有课程保留历史格式。
3. 新课放在现有阶段目录的 `DayNN/`。提供可运行的最小实现、测试或可复现步骤、可用的本地或云端路径、来源和研究题。遵照 [实验规则](references/benchmark.md)，按需扩充可复用的知识库。
4. 执行适用的 CPU、模拟器或实机验证、课程结构与相对链接检查。运行 `update_progress.py register N` 预览，再加 `--apply` 更新。生成课程保持学习完成状态和实验状态的独立性。README 导航链接课程，状态由 `PROGRESS.md` 展示。
5. 按适用授权在独立分支提交、推送并开 PR。返回课程入口、验证环境和真实结果、待完成的实验及前置、分支、Commit 和已创建的 PR URL。遇到远程阻塞时保留有效工作并报告具体阻塞。
6. 所有 56 日均生成时，给出阶段总结和后续专项研究建议。全部剩余候选均在开放 PR 中时，报告等待合并的课程。

## 按需加载

- 课程、复习、周复盘与技术审查使用 [teaching.md](references/teaching.md)。
- 专项研究、论文精读及开放性研究题使用 [research.md](references/research.md)。
- 设计、调试或解释实验使用 [benchmark.md](references/benchmark.md)。
- 需要远程查重、状态变更或发布时使用 [github.md](references/github.md)。单凭 skill 被加载或 GitHub 已登录，无法授权与任务无关的外部操作。
