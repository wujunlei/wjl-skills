---
name: project-memory-maintainer
description: "用于仓库需要初始化、修复、压缩或同步项目级记忆时；当 AGENTS.md 或 .memory 缺失、过长、过期或结构混乱时；当前端/后端事实需要分层维护时；或需要通过 Claude Code / Codex hooks 在代码、配置、测试、文档修改后保持项目记忆更新时。"
---

# 项目记忆管理专家

## 目标

维护仓库内的项目级记忆，让它保持紧凑、可路由、可验证，并且来自真实源码证据：

- `AGENTS.md` 是项目级 Agent 的短入口（Codex 原生入口）。
- `CLAUDE.md` 是 Claude Code 的项目入口，内容为极简指针指向 `AGENTS.md`，不承载独立知识。
- `.memory/index.md` 是 AI 第一入口，只负责导航和文件选择。
- `.memory/**` 保存长期有效的项目事实、决策、流程、命令、问题库和前后端分层知识。
- 前端事实和后端事实分开维护。
- 每次更新都要合并、去重、替换和精简，即使文件远低于行数上限也一样。
- 会话停止后的自动维护不能一味追加；必须按当前 diff 精炼更新受影响文件。

## 必读资源

执行 `init` 或 `sync` 前，必须阅读 `references/project-memory-layout.md`。

配置自动 hooks 时，必须阅读 `references/hook-template.md`，并优先使用 skill 自带脚本，不要凭记忆重写 hook 命令。

写入或更新项目记忆后，运行：

```bash
python3 ~/.claude/skills/project-memory-maintainer/scripts/validate_project_memory.py <project-root>
```

如果 skill 安装在 `~/.codex/` 下，把路径中的 `.claude` 替换为 `.codex`。如果当前使用的是未安装的 skill 副本，把脚本路径替换成本地 skill 路径。

## 硬性规则

- 把源码、配置、测试、脚本、文档和当前 diff 当作事实来源，不编造项目事实。
- 除非用户明确要求安装 hooks，否则只修改 `AGENTS.md`、`CLAUDE.md` 和 `.memory/**`。
- 内置 Codex Memories / Claude Code auto memory 只作为回忆线索；项目事实以仓库内记忆文件为准。
- `AGENTS.md` 必须不超过 200 行；`CLAUDE.md` 为极简指针（不超过 5 行），不承载独立知识。
- 每个 `.memory/**/*.md` 文件必须不超过 500 行。
- `AGENTS.md` 只能指向 `.memory/index.md` 和少量项目级硬规则，不承载详细知识。
- `.memory/index.md` 是默认入口；不确定读哪个 memory 文件时先读它。
- 不允许一次加载所有 `.memory/**`；按 `index.md` 路由到最小必要文件。
- 操作记录类记忆默认只保留最近 15 条，尤其是 `.memory/changelog.md`。
- 每次 `init` 和每次 `sync` 都必须执行合并、去重、精简；行数限制只是最终校验门槛，不是开始整理的触发条件。
- 保留人工备注，除非当前源码已经证明它过期；无法确认的内容放入 `待复核事项（Needs Review）`。
- 输出和面向用户的记忆内容默认使用简体中文；路径、命令、接口名、配置键等机器可读标识保持原样。

## 模式选择

符合以下任一条件时使用 `init`：

- 项目没有 `AGENTS.md` 或没有 `.memory/`。
- 记忆结构不完整，或不是标准目录结构。
- 现有 `AGENTS.md` 过长、混入大量细节、过期，或没有承担短入口职责。
- 用户要求初始化、修复、标准化或重建项目记忆。

符合以下任一条件时使用 `sync`：

- 当前会话修改了代码、配置、脚本、测试、文档、接口契约、数据库结构、部署配置或项目规则。
- hook dirty 标记表明项目文件被修改过。
- 用户要求更新或刷新项目记忆。

如果既需要创建或修复结构，又要吸收当前 diff，用 `init+sync`。

## init 流程

1. 定位项目根目录，优先使用 `git rev-parse --show-toplevel`，否则使用当前工作目录。
2. 有针对性地读取真实文件，优先使用 `rg`、`rg --files` 和已有 manifest，避免大范围无意义枚举。
3. 判断项目形态：纯前端、纯后端、全栈、monorepo、服务包、库项目或未知。
4. 从源码、配置、测试、脚本和文档中提取可验证事实。
5. 按 `references/project-memory-layout.md` 创建必需的 `AGENTS.md` 与 `.memory/` 结构。
6. 先生成 `.memory/index.md`，把常见任务路由到最小必要 memory 文件。
7. 如果已有旧 `AGENTS.md`，把仍可信的详细事实迁移到 `.memory/**`，删除重复或过期细节，并把 `AGENTS.md` 重写为不超过 200 行的入口文件。
8. 将前端和后端事实分别写入对应目录；把”为什么这样设计”写入 `.memory/decisions.md`，把”怎么干活”写入 `.memory/workflow.md`，把”已解决/重复风险/未解决问题”写入 `.memory/incidents.md`。
9. 无法确认的内容写入 `待复核事项（Needs Review）`，不要猜测。
10. 合并同类事实，删除重复内容，压缩冗长描述，只保留长期有用的记忆。
11. 在 `.memory/changelog.md` 增加一条初始化记录，同时保持最近 15 条记录限制。
12. 生成 `CLAUDE.md`（在 `AGENTS.md` 和 `.memory/` 完成后），内容为极简指针指向 `AGENTS.md`，不超过 5 行：
    ```markdown
    # Project Instructions

    See [AGENTS.md](./AGENTS.md) for all project-level rules, conventions, and memory pointers.
    ```
13. 运行校验脚本，并修复所有失败项。

## sync 流程

1. 根据 `git diff --name-only`、暂存区 diff，以及当前会话已编辑文件判断变更范围。
2. 如果没有相关变更且用户没有明确要求，说明项目记忆已经是当前状态。
3. 先读 `.memory/index.md`，再将变更文件路由到最小必要的 memory 文件，避免触碰无关记忆。
4. 阅读受影响源码文件和当前记忆章节。
5. 按”替换旧事实、合并同类事实、删除过期事实”的顺序更新，不做单纯追加日志。
6. 删除或修订被当前源码证伪的记忆；历史仍有价值时压缩进 `历史摘要（Historical Summary）`。
7. 问题修复优先更新 `.memory/incidents.md`，未解决的前端/后端局部问题同步到对应 `known-issues.md`。
8. 对每个被触碰的记忆文件执行压缩：合并重复事实、缩短示例、折叠低价值历史，并把不确定内容移到 `待复核事项（Needs Review）`。
9. 用一条简洁记录更新 `.memory/changelog.md`，并保留最近 15 条。
10. 确认 `CLAUDE.md` 存在且仍指向 `AGENTS.md`。如果 `CLAUDE.md` 不存在，按 init 流程第 12 步生成。CLAUDE.md 正常情况下无需修改，因为 AGENTS.md 路径不会变。
11. 运行校验脚本，并修复所有失败项。

## 路由提示

前端变更通常影响：

- `.memory/frontend/architecture.md`
- `.memory/frontend/coding.md`
- `.memory/frontend/api-client.md`
- `.memory/frontend/state.md`
- `.memory/frontend/routes.md`
- `.memory/frontend/known-issues.md`

后端变更通常影响：

- `.memory/backend/architecture.md`
- `.memory/backend/coding.md`
- `.memory/backend/api.md`
- `.memory/backend/database.md`
- `.memory/backend/security.md`
- `.memory/backend/jobs.md`
- `.memory/backend/known-issues.md`

跨领域变更通常影响：

- `.memory/index.md`
- `.memory/structure.md`
- `.memory/project.md`
- `.memory/decisions.md`
- `.memory/workflow.md`
- `.memory/commands.md`
- `.memory/testing.md`
- `.memory/deployment.md`
- `.memory/changelog.md`
- `.memory/incidents.md`

准确的文件职责和路径路由，以 `references/project-memory-layout.md` 为准。

## 维护矩阵

修改内容必须同步更新对应 memory：

| 修改内容 | 必须更新 |
| --- | --- |
| 新增模块 | `architecture` + `changelog` |
| 接口变化 | `backend/api.md` + `frontend/api-client.md` |
| SQL 变化 | `backend/database.md` |
| 权限变化 | `backend/security.md` + `frontend/routes.md` |
| Bug 修复 | `known-issues.md` 或 `incidents.md` |
| 架构调整 | `decisions.md` |
| 命令变化 | `commands.md` |
| 部署变化 | `deployment.md` |
| 测试变化 | `testing.md` |

## 精简标准

每次写入记忆都必须主动整理：

- 把等价规则合并成一条稳定规则。
- 用当前已验证命令替换旧命令变体。
- 把重复示例压缩成一个代表性示例。
- 删除临时调试过程，除非它仍能避免未来踩坑。
- 旧命令不要留在普通命令区；仍需防误用时移到 `废弃命令`。
- 将过期但仍有参考价值的信息压缩到 `历史摘要（Historical Summary）`。
- 近期操作保留为记录；较旧上下文如仍有价值，压缩成短摘要。
- 优先保留稳定约束、入口、命令、契约、决策原因、风险和注意事项，而不是叙事过程。

不要等文件接近 500 行才整理。合并时必须同步精简。

## Hook 行为

使用两段式 hook：

1. `PostToolUse` 在 `apply_patch|Edit|Write` 后调用 `scripts/mark_project_memory_dirty.sh`。
2. `Stop` 调用 `scripts/sync_project_memory_on_stop.sh`。

`Stop` 脚本在 Codex 端使用 `codex exec --disable hooks`，在 Claude Code 端使用等效的非递归调用方式，避免记忆更新递归触发同一条 hook 链。脚本自动检测当前环境选择正确命令。

hook 自动同步只能修改 `AGENTS.md`、`CLAUDE.md` 和 `.memory/**`。

自动同步尤其要避免无意义增长：如果当前变更只证实已有记忆，保持文件不变；如果旧事实被替代，原地更新旧条目而不是新增相似条目。

## 输出格式

完成 `init`、`sync` 或 `init+sync` 后，用简体中文回复：

```text
项目记忆更新摘要
- 模式：init | sync | init+sync
- 更新文件
- 已确认事实
- 已合并或精简内容
- 已移除过期内容
- 待复核事项
- 行数限制检查
- 验证结果
```

摘要要简短，并且基于证据。
