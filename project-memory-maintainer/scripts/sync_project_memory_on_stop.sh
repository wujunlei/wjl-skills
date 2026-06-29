#!/bin/sh
set -eu

root="$(git rev-parse --show-toplevel 2>/dev/null || pwd)"
state_dir="${CODEX_HOME:-${CLAUDE_CODE_HOME:-$HOME/.claude}}/project-memory-state"
key="$(printf '%s' "$root" | shasum | awk '{print $1}')"
marker="$state_dir/$key.dirty"

if [ ! -f "$marker" ]; then
  exit 0
fi

# 自动检测 CLI：优先 codex，否则 claude
cli_cmd=""
dispatch_args=""
if command -v codex >/dev/null 2>&1; then
  cli_cmd="codex"
  dispatch_args="exec --disable hooks --sandbox workspace-write --ephemeral"
elif command -v claude >/dev/null 2>&1; then
  cli_cmd="claude"
  dispatch_args="exec --no-resume"
else
  printf 'project-memory-maintainer: 未找到 codex 或 claude 命令，保留 dirty 标记：%s\n' "$marker" >&2
  exit 0
fi

prompt='使用 $project-memory-maintainer 根据当前仓库状态和 git diff 执行项目记忆 init 或 sync。只能修改 AGENTS.md、CLAUDE.md 和 .memory/**。必须维护 .memory/index.md 作为 AI 入口路由，并按 index 只读取和更新最小必要记忆文件。使用新的压缩记忆结构：公共文件为 index.md、project.md、workflow.md、commands.md、testing.md、history.md；按项目类型仅创建 frontend 或 backend 领域文件。保留人工备注。每次运行都必须替换旧事实、合并同类经验、删除过期记忆并压缩内容；不要机械追加。保持 AGENTS.md <= 120 行，CLAUDE.md <= 5 行，领域文件 <= 180 行。history.md 当前决策最多 8 条、问题库最多 8 条、最近变更最多 5 条。只有记忆事实实际变化时才更新最近变更。用简体中文输出简洁的项目记忆更新摘要。'

if $cli_cmd $dispatch_args --cd "$root" "$prompt"; then
  rm -f "$marker"
else
  printf 'project-memory-maintainer: 同步失败（%s），保留 dirty 标记：%s\n' "$cli_cmd" "$marker" >&2
  exit 1
fi
