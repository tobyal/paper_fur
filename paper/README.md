# 论文文件与同步

本地 `paper/` 是主要编辑源。双击 **`sync_paper.cmd`**：增量上传至服务器，再将论文文件提交并推送至 **`origin/main`**。窗口会保留结果，按任意键关闭。终端运行可用 `powershell -NoProfile -ExecutionPolicy Bypass -File paper/sync_paper.ps1`。

- `ori/`：原始论文版本；可放多个 Markdown。尚未初始化论文正文。
- `ori/figures/`：存放引用图片；同步时仅选择 PNG（扩展名不区分大小写）。PDF、SVG、JPG 等其他格式留在本地，自动跳过，不再报错。不放说明、脚本或占位文件。
- `ori/figure_mapping.md`：记录图编号、文件名、项目原图路径和论文内容对应。
- `ori/submission/`：投稿材料，可同步服务器，但由根目录 `.gitignore` 排除出 Git。
- 新期刊版本可直接创建 `paper/AEI/figures/`、`paper/AEI/submission/` 及该版本的 `figure_mapping.md`。同步自动发现，无需修改脚本。

同一版本中的正文使用相对路径，例如 `![Fig. 1](./figures/Fig_01.png)`。将选用图片**复制**到该版本的 `figures/`，保留项目原图；在映射表记录来源。空目录仅在本地和服务器存在，GitHub 在有文件后才显示。

连接复用根目录 `scripts/remote.ps1`、SSH 别名 `ubuntuA6000` 及现有 Git 远程 `origin`。发布目标由 `sync_paper_server.py` 顶部 `REMOTE`、`BRANCH` 指定，默认 `origin/main`。Windows 仅需现有 PowerShell/OpenSSH；服务器使用已有 Python 3 和 Git，无额外包。日常无需单独运行辅助程序。

服务器主工作区继续保留当前研究分支。论文镜像直接存放于独立稀疏工作区 `.git/paper-sync-main/paper/`（完整路径为 `/mnt/sda/ubuntu/lkx/papers/paper_fur/.git/paper-sync-main/paper/`），包括被忽略的 `submission/`。从远端最新 `main` 出发，仅提交白名单中的论文文件；研究根目录不再保存重复的 `paper/` 和 `prompt.md`。服务器 Prompt 保存在 `.git/paper-sync-main/prompt.md`。研究代码、图件历史与暂存区保持独立；发布区无需日常手动编辑。不重新启动反向代理。

同步按 SHA256 判断新增／修改，只传变化文件；同名服务器文件以本地内容为准。所有论文版本的 `figures/` 及其子目录仅同步 PNG，运行时显示跳过的非 PNG 文件数量；其他目录仍按原有规则同步。**本地删除或改名不会自动删除服务器旧文件**，需要清理时另行确认并处理。已经存在于服务器或 GitHub 的非 PNG 文件也不会被自动删除。远端独有文件保留且不会自动加入本次提交。所有版本中的 `submission/` 递归忽略；也遵守已有 Git 忽略规则。

主工作区已有暂存修改、已跟踪的投稿文件、链接路径或同步失败会明确报错并停止。发布区存在未处理修改、非论文待推送提交或与 `main` 历史分歧时同样停止。脚本不强制推送、不自动合并；推送失败时论文提交保留在独立发布区，排除问题后重跑可继续推送。避免在同步期间编辑论文或执行其他 Git 写操作。

根目录 `prompt.md` 用于追加论文任务，本次已纳入初始化；日常脚本严格只同步 `paper/`，不提交根目录 Prompt、代码、实验结果或其他已有工作。
