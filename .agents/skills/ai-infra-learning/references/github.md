
# GitHub 归档与状态证据

## 查重和任务分支

- 检查 `git status --short --branch`、远程地址及默认分支。梳理用户改动和本任务依赖。从已更新的默认分支建立独立分支；若需要与未提交的用户内容隔离，使用另一个工作树。相关分支或 PR 已存在时先复用。
- 在授权环境下核对默认分支文件树和开放 PR，例如 `gh pr list --state open` 后用 `gh pr view <number> --json files,headRefName,baseRefName,url` 确认涉及的 Day 目录。把其日期以 `--reserved-day N` 传给选择脚本，保留入口和链接。标题只能作线索。默认分支上的课程先同步或复用，再运行下一课选择。PR 查询不可用时报告查重范围；保留可安全生成的本地草稿，直到能核对远端再发布。
- 发布前检查差异、实际测试、无关文件及常见凭据。只暂存本任务文件，使用 Conventional Commits。推送前复查相关 PR，创建独立 PR 或更新已确认对应的分支。按任务授权操作，遵守分支保护，禁止 force push、自动合并和默认分支直推。云环境用其已连接的 GitHub 流程。推送超时后先查远程分支与 PR 状态再重试；无权或认证失败时停止外部写入，保留本地提交并报告错误。

## 进度证据

`progress.json` 区分课程产出、个人学习与实验。缺少记录的天数默认为 Planned。每次调用读 `PROGRESS.md` 时可用 `update_progress.py check` 核对快照，差异通过 `render` 预览和重建。

- **Generated** 需要实际课程入口。**Reviewed** 需要可查证的课程审查依据。**Archived** 需要已合并到默认分支的 GitHub PR 及合并提交。核对 `gh pr view <number> --json state,mergeCommit,baseRefName,files,url`，获取最新 `origin/main`，再使用 `archive`。开放 PR 在状态报告中单列。状态查询用 GitHub 的只读查询核对已合并的记录，标明与本地进度的差异，留待获授权的写入任务同步。脚本会检查合并提交在 `origin/main` 且包含该课程入口。
- **In Progress** 表示已开启学习。**Completed** 仅由用户确认，使用 `complete N --confirm-user` 记录。若省略日期，仅使用明确的当前学习日期；有歧义时询问。
- **Experiment Pending** 与 **Experiment Verified** 独立记录，附验证范围和实验报告。没有 GPU 实验结果时，GPU 状态继续 Pending，即使同一课程的 CPU 或模拟器测试通过。
- 状态工具默认预览。使用 `--apply` 时从同一数据生成 `PROGRESS.md`。查看命令的 `--help` 获取参数。仓库有实际变化后，按本次授权交付带证据的 Commit、分支、PR 链接。只读模式不应运行改动 Git 或文件的命令。
