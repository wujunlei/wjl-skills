#!/bin/sh
set -eu

root="$(git rev-parse --show-toplevel 2>/dev/null || true)"
if [ -z "$root" ]; then
  printf '%s\n' "project-memory-maintainer: 当前目录不是 Git 仓库，无法安装 pre-commit hook。" >&2
  exit 1
fi

skill_dir="$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)"
hook_dir="$root/.git/hooks"
hook_path="$hook_dir/pre-commit"
sync_script="$skill_dir/scripts/sync_project_memory_pre_commit.sh"

mkdir -p "$hook_dir"

if [ -f "$hook_path" ] && ! grep -q "project-memory-maintainer" "$hook_path"; then
  backup="$hook_path.project-memory-maintainer.bak"
  cp "$hook_path" "$backup"
  printf '%s\n' "project-memory-maintainer: 已备份现有 hook 到 $backup"
fi

cat > "$hook_path" <<EOF
#!/bin/sh
# project-memory-maintainer
exec sh "$sync_script"
EOF

chmod +x "$hook_path"
printf '%s\n' "project-memory-maintainer: pre-commit hook 已安装到 $hook_path"
