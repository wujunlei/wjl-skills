#!/bin/sh
set -eu

root="$(git rev-parse --show-toplevel 2>/dev/null || pwd)"
state_dir="${CODEX_HOME:-${CLAUDE_CODE_HOME:-$HOME/.claude}}/project-memory-state"
key="$(printf '%s' "$root" | shasum | awk '{print $1}')"
marker="$state_dir/$key.dirty"

mkdir -p "$state_dir"
{
  printf 'root=%s\n' "$root"
  date -u '+updated_at=%Y-%m-%dT%H:%M:%SZ'
} > "$marker"
