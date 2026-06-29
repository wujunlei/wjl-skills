# Hook 模板

只有在用户要求安装或配置项目记忆提交前同步时，才使用本参考。

## 推荐行为

- 使用 Git `pre-commit` hook，在提交前运行项目记忆同步。
- Claude Code、Codex、终端、IDE 触发的 `git commit` 都会经过该 hook。
- 如果同步导致 `AGENTS.md`、`CLAUDE.md` 或 `.memory/**` 变化，hook 退出失败并暂停提交。
- hook 不自动 `git add`，用户必须审阅记忆变更后手动暂存。
- 不再推荐 `Stop` hook，因为会话暂停时持久化容易产生无意义增长。

## 安装项目级 pre-commit hook

skill 安装到 `~/.claude/skills/project-memory-maintainer` 后，在目标 Git 仓库根目录运行：

```bash
sh "$HOME/.claude/skills/project-memory-maintainer/scripts/install_project_memory_pre_commit.sh"
```

如果 skill 安装在 `~/.codex/` 下，把路径中的 `.claude` 替换为 `.codex`。

安装脚本只写入项目级 `.git/hooks/pre-commit`，不会安装用户级 Codex 或 Claude Code hook。

## Agent 选择

`sync_project_memory_pre_commit.sh` 按以下顺序选择执行端：

1. `PROJECT_MEMORY_AGENT=codex` 时使用 `codex`。
2. `PROJECT_MEMORY_AGENT=claude` 时使用 `claude`。
3. 未设置时优先检测 `codex`，其次检测 `claude`。
4. 两者都不存在时失败，并提示手动运行 `$project-memory-maintainer sync`。

Codex 使用非递归调用：

```bash
codex exec --disable hooks --sandbox workspace-write --ephemeral --cd "$root" "$prompt"
```

Claude Code 使用非递归调用：

```bash
claude exec --no-resume "$prompt"
```

脚本会在仓库根目录中执行 Claude Code 命令。

## 提交暂停后的处理

如果 hook 输出“记忆已更新，本次提交已暂停”，执行：

```bash
git status --short
git diff -- AGENTS.md CLAUDE.md .memory
git add AGENTS.md CLAUDE.md .memory
git commit
```

第二次提交时，如果记忆没有新变化，hook 必须放行。

## 反循环要求

- 同步必须幂等。
- 不允许无条件更新时间戳。
- 不允许无条件追加 `history.md` 最近变更。
- 最近变更只在记忆事实确实变化时增加。
- `history.md` 最近变更最多保留 5 条。

## 旧版 Stop hook（不推荐）

新项目不要安装 Stop hook。它只作为旧配置迁移参考保留。

旧版行为是：`PostToolUse` 标记 dirty，`Stop` 调用同步脚本。该模式会在会话停止时持久化记忆，容易把临时上下文写入长期记忆，也不符合提交前审阅的目标。

如果已有旧配置，建议移除 `PostToolUse` 和 `Stop` 中的 project-memory-maintainer hook，改用本文件的 Git `pre-commit` 方案。

## 信任审核

Git `pre-commit` hook 是项目级脚本。安装前应确认团队接受提交前同步记忆；安装后首次提交可能触发 Codex 或 Claude Code 的命令审核。
