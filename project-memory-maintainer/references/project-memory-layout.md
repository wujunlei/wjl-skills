# 项目记忆结构

每次执行 `init` 和 `sync` 都要使用本参考。目标是让 `AGENTS.md` 保持短入口，`.memory/index.md` 负责路由，`.memory/**/*.md` 保存长期事实；更新时必须精炼替换，不做机械追加。

## 项目类型

先根据真实仓库证据识别项目类型：

- `frontend`：纯前端项目。
- `backend`：纯后端项目。
- `fullstack`：前后端同仓或 monorepo。
- `unknown`：证据不足或冲突过强。

识别时按证据计分，不只看单个文件。

前端证据包括：`package.json` 中的 `vite`、`next`、`nuxt`、`vue`、`react`、`svelte`、`angular`；`src/pages`、`src/views`、`src/components`、`app`、`pages`、`router`、`stores`；`vite.config.*`、`next.config.*`、`nuxt.config.*`、`webpack.config.*`；`vitest`、`playwright`、`cypress` 等前端测试配置。

后端证据包括：`pom.xml`、`build.gradle`、`go.mod`、`Cargo.toml`、`pyproject.toml`、`requirements.txt`、`Gemfile`；`src/main`、`controller`、`service`、`repository`、`entity`、`mapper`、`migration`、`api`、`routes`、`handlers`；`Dockerfile`、compose、server config、数据库 migration、队列或 scheduler；`package.json` 中的 `express`、`fastify`、`nest`、`koa`、`prisma`、`drizzle`。

## 必需目录树

公共文件固定存在：

```text
project-root/
├── AGENTS.md
├── CLAUDE.md
└── .memory/
    ├── index.md
    ├── project.md
    ├── workflow.md
    ├── commands.md
    ├── testing.md
    └── history.md
```

领域文件按项目类型创建：

```text
frontend/
├── overview.md
├── api-client.md
└── routes-state.md

backend/
├── overview.md
├── api-data.md
└── security-jobs.md
```

- 纯前端：公共文件 + `.memory/frontend/`。
- 纯后端：公共文件 + `.memory/backend/`。
- 全栈或 monorepo：公共文件 + `.memory/frontend/` + `.memory/backend/`。
- 未知项目：只创建公共文件，并在待复核事项中说明项目类型不确定。

## 文件职责

- `AGENTS.md`：项目级 Agent 入口，只指向 `.memory/index.md` 和少量硬规则。
- `CLAUDE.md`：Claude Code 极简入口，只指向 `AGENTS.md`。
- `.memory/index.md`：AI 第一入口，只做路由和最小读取规则。
- `.memory/project.md`：项目定位、技术栈、仓库结构、核心模块、全局约束。
- `.memory/workflow.md`：开发流程、提交流程、AI 工作约束、禁止行为。
- `.memory/commands.md`：启动、构建、测试、部署、memory 维护命令。
- `.memory/testing.md`：测试策略、必跑组合、测试数据、覆盖缺口。
- `.memory/history.md`：当前决策、问题库、最近 5 条变更。
- `.memory/frontend/overview.md`：前端架构、编码约定、组件边界、UI 风险。
- `.memory/frontend/api-client.md`：请求入口、鉴权、错误处理、接口契约。
- `.memory/frontend/routes-state.md`：路由、权限菜单、URL/页面/缓存状态。
- `.memory/backend/overview.md`：后端架构、编码约定、模块边界、分层规则。
- `.memory/backend/api-data.md`：API、返回结构、数据库、实体、迁移规则。
- `.memory/backend/security-jobs.md`：认证、权限、安全配置、任务、队列、调度。

## 质量预算

- `AGENTS.md` 不超过 120 行。
- `CLAUDE.md` 不超过 5 行。
- `.memory/index.md` 不超过 120 行。
- `.memory/project.md` 不超过 160 行。
- `.memory/workflow.md` 不超过 180 行。
- `.memory/commands.md` 不超过 180 行。
- `.memory/testing.md` 不超过 160 行。
- `.memory/history.md` 不超过 180 行。
- `.memory/frontend/*.md` 和 `.memory/backend/*.md` 均不超过 180 行。
- `history.md` 当前决策最多 8 条，问题库最多 8 条，最近变更最多 5 条。

质量预算是硬门槛。每次写入记忆都要主动压缩，不要等接近行数限制才整理。

## AGENTS.md 形态

`AGENTS.md` 只做入口，不做知识堆放：

```markdown
# 项目 Agent 指令

## 记忆系统
- 项目事实保存在 `.memory/`。
- 优先阅读 `.memory/index.md`，再按任务读取最小必要记忆文件。
- 保持 `AGENTS.md` <= 120 行，并遵守 `.memory/**` 质量预算。
- `.memory/**` 只在用户明确要求、维护项目记忆或 Git `pre-commit` hook 触发时同步；普通任务收尾不自动写入。

## 项目规则
- 这里只保留稳定的项目级硬规则。
- 架构、命令、API、数据库、部署、决策和问题库细节迁移到 `.memory/`。

## 记忆入口
- `.memory/index.md`：AI 入口索引和文件选择规则。
```

## index.md 框架

`index.md` 只写当前项目实际存在的文件路由：

```markdown
# Memory Index

## 项目类型
- 类型：frontend | backend | fullstack | unknown

## 默认读取
- `project.md`
- `workflow.md`

## 常见任务路由
- 项目结构、技术栈、模块定位：`project.md`
- 开发流程、提交约束、AI 工作规则：`workflow.md`
- 命令、脚本、部署入口：`commands.md`
- 测试策略和必跑检查：`testing.md`
- 决策、问题库、最近变化：`history.md`

## 前端任务
- 架构、组件、编码、UI 风险：`frontend/overview.md`
- 请求、鉴权、错误处理、接口契约：`frontend/api-client.md`
- 路由、权限菜单、页面状态、缓存状态：`frontend/routes-state.md`

## 后端任务
- 架构、编码、模块边界、分层规则：`backend/overview.md`
- API、返回结构、数据库、实体、迁移：`backend/api-data.md`
- 认证、权限、安全配置、任务、队列、调度：`backend/security-jobs.md`

## 禁止规则
- 不允许一次加载所有 memory。
- 不确定先读 `index.md`。
```

纯前端项目不写后端任务路由；纯后端项目不写前端任务路由；未知项目只写公共路由。

## history.md 框架

```markdown
# History

## 当前决策
- DEC-001: <标题>。原因：...；影响：...；关联：...

## 问题库
- INC-001: <问题>。原因：...；处理：...；防复发：...

## 最近变更
- 2026-06-29: sync - <一句话>

## 历史摘要

## 待复核事项
```

超过数量上限时，如果旧内容仍有价值，压缩到 `历史摘要`；无长期价值则删除。

## 合并映射

旧结构迁移到新结构时使用以下映射：

```text
.memory/structure.md              -> index.md + workflow.md
.memory/decisions.md              -> history.md / 当前决策
.memory/incidents.md              -> history.md / 问题库
.memory/changelog.md              -> history.md / 最近变更
frontend/architecture.md          -> frontend/overview.md
frontend/coding.md                -> frontend/overview.md
frontend/known-issues.md          -> frontend/overview.md 或 history.md / 问题库
frontend/state.md                 -> frontend/routes-state.md
frontend/routes.md                -> frontend/routes-state.md
backend/architecture.md           -> backend/overview.md
backend/coding.md                 -> backend/overview.md
backend/known-issues.md           -> backend/overview.md 或 history.md / 问题库
backend/api.md                    -> backend/api-data.md
backend/database.md               -> backend/api-data.md
backend/security.md               -> backend/security-jobs.md
backend/jobs.md                   -> backend/security-jobs.md
```

旧结构文件只在迁移期出现。新结构校验模式下发现旧文件应报错；迁移模式下可作为 warning。

## 路由规则

按证据路由，不只按文件名判断。

前端示例：

- 页面、路由、菜单、权限显示 -> `frontend/routes-state.md`。
- 组件、样式、设计 token、前端编码约定 -> `frontend/overview.md`。
- 请求入口、生成的 client、鉴权、错误处理 -> `frontend/api-client.md`。
- `package.json`、Vite/Next/Nuxt/Webpack 配置 -> `commands.md`、`frontend/overview.md`、`testing.md`。

后端示例：

- controllers/routes/handlers -> `backend/api-data.md`。
- services/modules/use-cases -> `backend/overview.md`。
- entities/models/migrations/repositories/mappers -> `backend/api-data.md`。
- auth/security/middleware/permissions -> `backend/security-jobs.md`。
- jobs/queues/schedulers/workers -> `backend/security-jobs.md`。
- Docker/CI/env/deploy scripts -> `commands.md`，必要时同步领域文件。

跨领域示例：

- README/docs/rules -> `project.md`、`workflow.md`、`commands.md`，或最具体的领域文件。
- 架构原因、弃用方案、关键取舍 -> `history.md` 当前决策。
- 已解决问题、重复踩坑风险、跨端问题 -> `history.md` 问题库。
- 测试配置和 helper -> `testing.md`。
- monorepo 包结构 -> `project.md`，以及对应领域 `overview.md`。

## 精简规则

每次写入记忆都必须主动整理：

1. 证据优先：只保留能被源码、配置、测试、脚本、文档或当前 diff 支撑的事实。
2. 替换优先：新事实替换旧事实，不并排保留两个版本。
3. 合并同类项：多条相似经验合并为一条稳定规则，并保留一个代表性文件引用。
4. 删除低价值过程：删除临时调试过程、一次性操作、无复用价值的报错流水。
5. 历史压缩：过期但仍有防误用价值的内容压到历史摘要，无参考价值的过期内容删除。
6. 冲突处理：记忆和当前源码冲突时，以当前源码为准；无法确认时放入待复核事项。
7. 日志节制：最近变更只记录记忆事实变化，不记录“运行了 sync”。

优先保留稳定约束、入口、命令、契约、决策原因、风险和注意事项，而不是叙事过程。
