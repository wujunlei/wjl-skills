#!/bin/sh
set -eu

root="$(git rev-parse --show-toplevel 2>/dev/null || pwd)"
skill_dir="$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)"
validator="$skill_dir/scripts/validate_project_memory.py"
memory_paths='AGENTS.md CLAUDE.md .memory'

if ! git -C "$root" diff --cached --quiet -- . ':!AGENTS.md' ':!CLAUDE.md' ':!.memory/**'; then
  has_project_changes=1
else
  has_project_changes=0
fi

if [ "$has_project_changes" -eq 0 ]; then
  python3 "$validator" "$root"
  exit $?
fi

agent="${PROJECT_MEMORY_AGENT:-}"
cli_cmd=""
dispatch_args=""

if [ "$agent" = "codex" ]; then
  cli_cmd="codex"
  dispatch_args="exec --disable hooks --sandbox workspace-write --ephemeral"
elif [ "$agent" = "claude" ]; then
  cli_cmd="claude"
  dispatch_args="exec --no-resume"
elif command -v codex >/dev/null 2>&1; then
  cli_cmd="codex"
  dispatch_args="exec --disable hooks --sandbox workspace-write --ephemeral"
elif command -v claude >/dev/null 2>&1; then
  cli_cmd="claude"
  dispatch_args="exec --no-resume"
else
  printf '%s\n' "project-memory-maintainer: 未找到 codex 或 claude。请手动运行 \$project-memory-maintainer sync 后重试提交。" >&2
  exit 1
fi

before="$(git -C "$root" status --porcelain -- AGENTS.md CLAUDE.md .memory 2>/dev/null || true)"

prompt='使用 $project-memory-maintainer 根据当前仓库 staged diff 和工作区状态执行项目记忆 sync。只能修改 AGENTS.md、CLAUDE.md 和 .memory/**。使用新的压缩记忆结构：公共文件为 index.md、project.md、workflow.md、commands.md、testing.md、history.md；按项目类型仅创建 frontend 或 backend 领域文件。每次同步必须替换旧事实、合并同类经验、删除过期记忆并压缩内容。history.md 当前决策最多 8 条、问题库最多 8 条、最近变更最多 5 条。禁止无条件更新时间戳，禁止无条件追加最近变更。如果当前变更只证实已有记忆，保持文件不变。使用简体中文输出项目记忆更新摘要。'

if [ "$cli_cmd" = "codex" ]; then
  if ! $cli_cmd $dispatch_args --cd "$root" "$prompt"; then
    printf '%s\n' "project-memory-maintainer: codex 同步失败，提交已暂停。" >&2
    exit 1
  fi
else
  if ! (cd "$root" && $cli_cmd $dispatch_args "$prompt"); then
    printf '%s\n' "project-memory-maintainer: claude 同步失败，提交已暂停。" >&2
    exit 1
  fi
fi

python3 "$validator" "$root"

after="$(git -C "$root" status --porcelain -- AGENTS.md CLAUDE.md .memory 2>/dev/null || true)"

if [ "$before" != "$after" ]; then
  printf '%s\n' "project-memory-maintainer: 记忆已更新，本次提交已暂停。"
  printf '%s\n' "请审阅 AGENTS.md / CLAUDE.md / .memory/**。"
  printf '%s\n' "确认后运行：git add $memory_paths && git commit"
  exit 1
fi
