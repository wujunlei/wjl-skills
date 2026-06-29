---
name: project-memory-maintainer
description: "用于仓库需要初始化、修复、压缩或同步项目级记忆时；当 AGENTS.md、CLAUDE.md 或 .memory 缺失、过长、过期或结构混乱时；当前端/后端事实需要按项目类型维护时；或需要通过 Git pre-commit 在提交前保持项目记忆更新时。"
---

# 项目记忆管理专家

## 目标

维护仓库内的项目级记忆，让它保持紧凑、可路由、可验证，并且来自真实源码证据：

- `AGENTS.md` 是 Codex 原生项目入口，只保留短规则和 `.memory/index.md` 指针。
- `CLAUDE.md` 是 Claude Code 项目入口，内容为极简指针指向 `AGENTS.md`。
- `.memory/index.md` 是 AI 第一入口，只负责导航和最小读取选择。
- `.memory/project.md`、`workflow.md`、`commands.md`、`testing.md`、`history.md` 保存公共长期事实。
- `.memory/frontend/**` 只在纯前端或全栈项目创建。
- `.memory/backend/**` 只在纯后端或全栈项目创建。
- `history.md` 合并当前决策、问题库和最近 5 条变更。
- 每次更新都要合并、去重、替换、删除过期事实和压缩经验，即使文件远低于行数上限也一样。

## 必读资源

执行 `init` 或 `sync` 前，必须阅读 `references/project-memory-layout.md`。

配置提交前自动同步时，必须阅读 `references/hook-template.md`，并优先使用 skill 自带脚本，不要凭记忆重写 hook 命令。

写入或更新项目记忆后，运行：

```bash
python3 ~/.claude/skills/project-memory-maintainer/scripts/validate_project_memory.py <project-root>
```

如果 skill 安装在 `~/.codex/` 下，把路径中的 `.claude` 替换为 `.codex`。如果当前使用的是未安装的 skill 副本，把脚本路径替换成本地 skill 路径。

## 硬性规则

- 把源码、配置、测试、脚本、文档和当前 diff 当作事实来源，不编造项目事实。
- 除非用户明确要求安装 hooks，否则只修改 `AGENTS.md`、`CLAUDE.md` 和 `.memory/**`。
- 内置 Codex Memories / Claude Code auto memory 只作为回忆线索；项目事实以仓库内记忆文件为准。
- `AGENTS.md` 必须不超过 120 行；`CLAUDE.md` 不超过 5 行。
- `.memory/index.md` 不超过 120 行；`project.md`、`testing.md` 不超过 160 行；`workflow.md`、`commands.md`、`history.md` 不超过 180 行；领域文件不超过 180 行。
- 操作记录类记忆默认只保留最近 5 条，尤其是 `.memory/history.md` 的最近变更。
- `history.md` 当前决策最多 8 条，问题库最多 8 条，最近变更最多 5 条。
- `AGENTS.md` 只能指向 `.memory/index.md` 和少量项目级硬规则，不承载详细知识。
- `.memory/index.md` 是默认入口；不确定读哪个 memory 文件时先读它。
- 不允许一次加载所有 `.memory/**`；按 `index.md` 路由到最小必要文件。
- 每次 `init` 和 `sync` 都必须执行合并、去重、精简和过期事实删除；行数限制只是最终校验门槛。
- 保留人工备注，除非当前源码已经证明它过期；无法确认的内容放入 `待复核事项（Needs Review）`。
- 输出和面向用户的记忆内容默认使用简体中文；路径、命令、接口名、配置键等机器可读标识保持原样。

## 权威位置规则

- 同一条规则或事实只能保留一个权威位置。入口级行为规则放 `AGENTS.md`，项目事实按职责放入唯一的 `.memory/**` 文件；其它文件删除重复内容或只保留必要入口指针。

## 项目类型

每次 `init`、`sync` 和校验都要识别项目类型：

- `frontend`：只创建公共文件 + `.memory/frontend/**`。
- `backend`：只创建公共文件 + `.memory/backend/**`。
- `fullstack`：创建公共文件 + `.memory/frontend/**` + `.memory/backend/**`。
- `unknown`：只创建公共文件，并把不确定原因写入待复核事项。

识别按证据计分：前端证据包括前端依赖、页面/组件/路由目录和 Vite/Next/Nuxt/Webpack 配置；后端证据包括后端 manifest、controller/service/repository/entity/migration、server config、队列和 scheduler。

## 模式选择

符合以下任一条件时使用 `init`：

- 项目没有 `AGENTS.md`、`CLAUDE.md` 或 `.memory/`。
- 记忆结构不完整，或不是当前标准目录结构。
- 现有 `AGENTS.md` 过长、混入大量细节、过期，或没有承担短入口职责。
- 用户要求初始化、修复、标准化或重建项目记忆。

符合以下任一条件时使用 `sync`：

- 用户明确要求更新、刷新、压缩或修复项目记忆。
- Git pre-commit 正在提交前同步记忆。
- 当前任务本身是在维护项目记忆，且需要吸收已确认的项目事实变化。

如果既需要创建或修复结构，又要吸收当前 diff，用 `init+sync`。

## init 流程

1. 定位项目根目录，优先使用 `git rev-parse --show-toplevel`，否则使用当前工作目录。
2. 有针对性地读取真实文件，优先使用 `rg`、`rg --files` 和已有 manifest。
3. 识别项目类型：`frontend`、`backend`、`fullstack`、`unknown`。
4. 从源码、配置、测试、脚本和文档中提取可验证事实。
5. 按 `references/project-memory-layout.md` 创建公共文件和必要领域文件。
6. 先生成 `.memory/index.md`，把常见任务路由到最小必要 memory 文件。
7. 如果存在旧结构，把可信事实按合并映射迁移到新文件。
8. 将旧 `decisions.md`、`incidents.md`、`changelog.md` 合并到 `history.md`。
9. 删除当前源码已证伪的旧事实；无法确认的人工备注进入待复核事项。
10. 合并同类事实，删除重复内容，压缩冗长描述，只保留长期有用的记忆。
11. 只有记忆事实实际变化时，才更新 `history.md` 最近变更，并保持最近 5 条。
12. 生成或修复 `CLAUDE.md`，内容为极简指针指向 `AGENTS.md`。
13. 运行校验脚本，并修复所有失败项。

## sync 流程

1. 根据 staged diff、unstaged diff 和当前会话已编辑文件判断变更范围。
2. 如果没有相关变更且用户没有明确要求，说明项目记忆已经是当前状态。
3. 先读 `.memory/index.md`，再将变更文件路由到最小必要 memory 文件。
4. 如果项目类型变化，补建必要领域文件；旧领域文件先迁移或待复核，不直接删除人工知识。
5. 阅读受影响源码文件和当前记忆章节。
6. 按替换旧事实、合并同类经验、删除过期事实、压缩记录的顺序更新，并遵守“权威位置规则”。
7. 如果记忆和当前源码冲突，以当前源码为准；不确定内容移到待复核事项。
8. 只有记忆事实实际变化时，才更新 `history.md` 最近变更。
9. 确认 `CLAUDE.md` 存在且仍指向 `AGENTS.md`。
10. 运行校验脚本，并修复所有失败项。

## 路由提示

前端变更通常影响：

- `.memory/frontend/overview.md`
- `.memory/frontend/api-client.md`
- `.memory/frontend/routes-state.md`

后端变更通常影响：

- `.memory/backend/overview.md`
- `.memory/backend/api-data.md`
- `.memory/backend/security-jobs.md`

跨领域变更通常影响：

- `.memory/index.md`
- `.memory/project.md`
- `.memory/workflow.md`
- `.memory/commands.md`
- `.memory/testing.md`
- `.memory/history.md`

准确的文件职责和路径路由，以 `references/project-memory-layout.md` 为准。

## 维护矩阵

| 修改内容 | 用户要求同步时优先检查 |
| --- | --- |
| 新增模块 | 对应 `overview.md` + 必要时 `history.md` |
| 接口变化 | `backend/api-data.md` + `frontend/api-client.md` |
| SQL 或实体变化 | `backend/api-data.md` |
| 权限变化 | `backend/security-jobs.md` + `frontend/routes-state.md` |
| Bug 修复 | `history.md` 问题库或对应领域风险 |
| 架构调整 | `history.md` 当前决策 |
| 命令变化 | `commands.md` |
| 部署变化 | `commands.md` |
| 测试变化 | `testing.md` |

## 精简标准

每次写入记忆都必须主动整理：

1. 证据优先：只保留能被源码、配置、测试、脚本、文档或当前 diff 支撑的事实。
2. 替换优先：新事实替换旧事实，不并排保留两个版本。
3. 合并同类项：多条相似经验合并为一条稳定规则，并保留一个代表性文件引用。
4. 删除低价值过程：删除临时调试过程、一次性操作、无复用价值的报错流水。
5. 历史压缩：过期但仍有防误用价值的内容压到历史摘要，无参考价值的过期内容删除。
6. 冲突处理：记忆和当前源码冲突时，以当前源码为准；无法确认时放入待复核事项。
7. 日志节制：最近变更只记录记忆事实变化，不记录“运行了 sync”。

优先保留稳定约束、入口、命令、契约、决策原因、风险和注意事项，而不是叙事过程。

## Hook 行为

推荐使用 Git `pre-commit` hook：

1. `pre-commit` 调用 `scripts/sync_project_memory_pre_commit.sh`。
2. 脚本自动检测 `PROJECT_MEMORY_AGENT`、`codex` 或 `claude`。
3. 同步只能修改 `AGENTS.md`、`CLAUDE.md` 和 `.memory/**`。
4. 如果同步导致记忆文件变化，hook 阻止本次提交，提示用户审阅并手动 `git add` 后重试。
5. 如果记忆无新变化，hook 放行提交。

不再推荐会话 `Stop` hook 持久化。旧 `PostToolUse` + `Stop` 配置只作为迁移参考，不应安装到新项目。

## 输出格式

完成 `init`、`sync` 或 `init+sync` 后，用简体中文回复：

```text
项目记忆更新摘要
- 模式：init | sync | init+sync
- 项目类型：frontend | backend | fullstack | unknown
- 更新文件
- 已确认事实
- 已合并或精简内容
- 已移除过期内容
- 待复核事项
- 质量预算检查
- 验证结果
- pre-commit 状态：放行 | 已暂停提交，需审阅并 git add
```

摘要要简短，并且基于证据。
