# Hook 模板

只有在用户要求安装或配置项目记忆自动同步时，才使用本参考。

## 行为

- `PostToolUse` 在 `apply_patch`、`Edit` 或 `Write` 后标记当前项目为 dirty。
- `Stop` 检查 dirty 标记并运行 `$project-memory-maintainer`。
- `Stop` hook 在 Codex 端使用 `codex exec --disable hooks`，在 Claude Code 端使用等效非递归调用；脚本自动检测环境选择正确命令。
- 同步提示词限制自动流程只能修改 `AGENTS.md`、`CLAUDE.md` 和 `.memory/**`。
- 自动同步必须维护 `.memory/index.md` 路由，只读取和更新最小必要 memory 文件。
- 自动同步必须替换、合并、去重并精简记忆；不要把每次会话都追加成流水账。

## Claude Code 配置（settings.json）

skill 安装到 `~/.claude/skills/project-memory-maintainer` 后，在项目的 `.claude/settings.json` 或用户级 `~/.claude/settings.json` 中添加以下 hooks：

```json
{
  "hooks": {
    "PostToolUse": [
      {
        "matcher": "Edit|Write",
        "hooks": [
          {
            "type": "command",
            "command": "sh \"$HOME/.claude/skills/project-memory-maintainer/scripts/mark_project_memory_dirty.sh\"",
            "timeout": 30
          }
        ]
      }
    ],
    "Stop": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "sh \"$HOME/.claude/skills/project-memory-maintainer/scripts/sync_project_memory_on_stop.sh\"",
            "timeout": 600
          }
        ]
      }
    ]
  }
}
```

如果 skill 安装在 `~/.codex/` 下，把路径中的 `.claude` 替换为 `.codex`。

## Codex 用户级 hooks.json

skill 安装到 `~/.codex/skills/project-memory-maintainer` 后，把下面配置创建或合并进 `~/.codex/hooks.json`。

```json
{
  "hooks": {
    "PostToolUse": [
      {
        "matcher": "apply_patch|Edit|Write",
        "hooks": [
          {
            "type": "command",
            "command": "sh \"$HOME/.codex/skills/project-memory-maintainer/scripts/mark_project_memory_dirty.sh\"",
            "timeout": 30,
            "statusMessage": "标记项目记忆待同步"
          }
        ]
      }
    ],
    "Stop": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "sh \"$HOME/.codex/skills/project-memory-maintainer/scripts/sync_project_memory_on_stop.sh\"",
            "timeout": 600,
            "statusMessage": "同步项目记忆"
          }
        ]
      }
    ]
  }
}
```

## Codex Inline TOML 等价配置

如果用户更希望写入 `~/.codex/config.toml`，使用下面形式。同一个配置层尽量只保留一种 hooks 表示。

```toml
[[hooks.PostToolUse]]
matcher = "apply_patch|Edit|Write"

[[hooks.PostToolUse.hooks]]
type = "command"
command = 'sh "$HOME/.codex/skills/project-memory-maintainer/scripts/mark_project_memory_dirty.sh"'
timeout = 30
statusMessage = "标记项目记忆待同步"

[[hooks.Stop]]

[[hooks.Stop.hooks]]
type = "command"
command = 'sh "$HOME/.codex/skills/project-memory-maintainer/scripts/sync_project_memory_on_stop.sh"'
timeout = 600
statusMessage = "同步项目记忆"
```

## 信任审核

- **Claude Code**：在 `settings.json` 中配置的 command hooks 需要在 `/hooks` 面板中审批。安装后打开 `/hooks`，信任这两条 hook 定义。
- **Codex**：Codex 会要求审核和信任非 managed 的 command hooks。安装后，在 Codex 中打开 `/hooks`，信任这两条 hook 定义。
