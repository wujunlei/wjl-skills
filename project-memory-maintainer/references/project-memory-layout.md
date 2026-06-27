# 项目记忆结构

每次执行 `init` 和 `sync` 都要使用本参考。目标是让 `AGENTS.md` 保持短入口，`.memory/index.md` 负责路由，`.memory/**/*.md` 保存长期知识；更新时必须精炼替换，不做机械追加。

## 必需目录树

```text
project-root/
├── AGENTS.md
└── .memory/
    ├── structure.md
    ├── index.md
    ├── project.md
    ├── decisions.md
    ├── workflow.md
    ├── commands.md
    ├── testing.md
    ├── deployment.md
    ├── changelog.md
    ├── incidents.md
    ├── backend/
    │   ├── architecture.md
    │   ├── coding.md
    │   ├── api.md
    │   ├── database.md
    │   ├── security.md
    │   ├── jobs.md
    │   └── known-issues.md
    └── frontend/
        ├── architecture.md
        ├── coding.md
        ├── api-client.md
        ├── state.md
        ├── routes.md
        └── known-issues.md
```

## 分层职责

- `AGENTS.md`：项目级入口规则，不超过 200 行；只说明记忆入口和少量项目硬约束。
- `.memory/index.md`：AI 第一入口，只做导航和文件选择，避免全量读取 memory。
- `.memory/*.md`：长期知识库，保存项目事实、决策、流程、命令、部署、测试、问题和最近变化。
- `.memory/changelog.md`：最近状态，只保留最近 15 条。
- `.memory/decisions.md`：记录“为什么这么设计”，不记录“做了什么”。
- `.memory/incidents.md`：历史问题库，减少重复踩坑。

## 行数限制

- `AGENTS.md`：不超过 200 行。
- 每个 `.memory/**/*.md`：不超过 500 行。
- 操作记录类记忆：默认只保留最近 15 条，尤其是 `changelog.md`。
- 每次运行都要合并和精简；这些限制是最终校验门槛，不是清理触发条件。

## AGENTS.md 形态

`AGENTS.md` 只做入口，不做知识堆放：

```markdown
# 项目 Agent 指令

## 记忆系统
- 项目事实保存在 `.memory/`。
- 优先阅读 `.memory/index.md`，再按任务读取最小必要记忆文件。
- 保持 `AGENTS.md` <= 200 行，`.memory/**/*.md` <= 500 行。
- 代码、配置、测试、文档或契约变更后，使用 `$project-memory-maintainer` 同步记忆。

## 项目规则
- 这里只保留稳定的项目级工作规则。
- 架构、命令、API、数据库、部署、决策和问题库细节迁移到 `.memory/`。

## 记忆入口
- `.memory/index.md`：AI 入口索引和文件选择规则。
```

路径、命令和文件名保持原样。

## index.md 框架

```markdown
# Memory Index

## 项目地图

### 项目概览
- `project.md`

### 后端修改
读取：
- `backend/architecture.md`
- `backend/coding.md`

### 前端修改
读取：
- `frontend/architecture.md`
- `frontend/coding.md`
- `frontend/api-client.md`
- `frontend/state.md`
- `frontend/routes.md`
- `frontend/known-issues.md`

### 数据库修改
读取：
- `backend/database.md`

### 问题排查
读取：
- `incidents.md`
- `backend/known-issues.md`
- `frontend/known-issues.md`

## 文件选择规则

### 修改接口
必须读取：
- `backend/api.md`
- `frontend/api-client.md`

### 修改权限
必须读取：
- `backend/security.md`
- `frontend/routes.md`

### 修改任务
必须读取：
- `backend/jobs.md`

## 禁止规则

- 不允许一次加载所有 memory。
- 不确定先读 `index.md`。
```

## 顶层文件框架

### structure.md

记录记忆系统设计说明和维护矩阵：

```markdown
# Memory Structure

## 设计目标

## 文件职责

## 读取原则

## 更新原则

## 路由矩阵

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

## 待复核事项
```

### project.md

项目身份证。禁止写 API、SQL、bug、命令。

```markdown
# Project

## 项目定位

### 业务目标

### 核心能力

### 非目标范围

## 技术栈

### 后端

### 前端

### 存储

## 仓库结构

### 后端目录

### 前端目录

## 核心模块

### 用户体系

### 代理体系

### OceanEngine

## 全局约束

### 不允许

### 必须保持

## 待复核事项
```

### decisions.md

只记录设计原因，不记录流水账。

```markdown
# Decisions

## 当前有效决策

### DEC-001 <标题>

时间：

原因：

方案：

影响：

关联文件：

---

## 废弃决策

## 待确认决策
```

### workflow.md

告诉 AI 怎么干活，避免重复造轮子。

```markdown
# Workflow

## 开发流程

### 修改代码前

1. 搜索已有实现。
2. 查看 memory。
3. 不创建重复组件。

### 后端修改流程

### 前端修改流程

### 数据库修改流程

## 提交前检查

## 禁止行为
```

### commands.md

```markdown
# Commands

## 环境检查

## 后端

### 启动

### 编译

### 测试

## 前端

### 安装

### 启动

### 构建

## 数据库

## memory 维护

## 废弃命令
```

### testing.md

```markdown
# Testing

## 测试原则

## 测试框架

## Profile

### local

### test

## 数据准备

## 后端测试

### Service

### Controller

### Repository

## 前端测试

## 必跑测试组合

## 已知覆盖缺口
```

### deployment.md

```markdown
# Deployment

## 运行模型

## 环境变量

### 必填

### 可选

## 数据库

## Redis

## 外部服务

### OceanEngine

## 启动流程

## 部署风险

## 待复核
```

### incidents.md

历史问题库，比局部 known-issues 更适合记录已解决问题和重复风险。

```markdown
# Incidents

## 已解决问题

### INC-001 <标题>

时间：

现象：

原因：

错误方案：

正确方案：

涉及文件：

---

## 重复风险

## 未解决问题
```

## 后端文件框架

### backend/architecture.md

```markdown
# Backend Architecture

## 后端概览

## 分层模型

### Controller

### Service

### Repository

## 核心业务域

### Channel

### Proxy

### OceanEngine

## 数据流

## 模块边界

## 禁止跨层调用
```

### backend/coding.md

```markdown
# Backend Coding

## Java 规范

## Entity 规则

## DTO 规则

## ID 规则

## Response 规则

## Exception 规则

## Log 规则

## Cache 规则

## 禁止模式
```

### backend/api.md

```markdown
# Backend API

## API 原则

## 客户端 API

## 管理后台 API

## OAuth API

## 第三方 API

## 返回结构

## 错误码

## 修改接口流程
```

### backend/database.md

```markdown
# Backend Database

## Schema 来源

## 表分类

### 用户

### 权限

### 代理

### 配置

## 字段规范

## ID 规范

## 索引规范

## Migration 规则

## 禁止操作
```

### backend/security.md

```markdown
# Backend Security

## 认证

## JWT

## Cookie

## 权限模型

## RBAC

## 密码加密

## 敏感配置

## 测试差异
```

### backend/jobs.md

```markdown
# Backend Jobs

## 调度框架

## Job 列表

## 触发条件

## 重试规则

## 并发控制

## 新增 Job 流程
```

### backend/known-issues.md

```markdown
# Backend Known Issues

## 后端风险

## 状态异常

## 历史坑

## 待修复
```

## 前端文件框架

### frontend/architecture.md

```markdown
# Frontend Architecture

## 前端模型

## 页面组织

## Layout

## Component 分层

## 静态资源

## 模块边界
```

### frontend/coding.md

```markdown
# Frontend Coding

## HTML 规则

## CSS 规则

## JS 规则

## 表格页面

## 表单页面

## 弹窗

## 禁止视觉改动
```

### frontend/api-client.md

```markdown
# Frontend API Client

## 请求入口

## Auth 处理

## Error 处理

## Loading 状态

## Export 流程

## OAuth 流程
```

### frontend/state.md

```markdown
# Frontend State

## 状态分类

## 页面状态

## URL 状态

## Cookie 状态

## Storage 状态

## 同步规则
```

### frontend/routes.md

```markdown
# Frontend Routes

## 页面路由

## API 路径

## 白名单

## 权限菜单

## 新增路由流程
```

### frontend/known-issues.md

```markdown
# Frontend Known Issues

## UI 风险

## 浏览器兼容

## 状态异常

## 历史坑

## 待修复
```

## 路由规则

按证据路由，不只按文件名判断。

前端示例：

- `src/views/**`、`pages/**`、`app/**`、`routes/**`、`router/**` -> `frontend/routes.md`、`frontend/architecture.md`。
- `src/components/**`、`components/**`、样式、设计 token -> `frontend/coding.md`。
- `src/api/**`、`lib/api/**`、生成的 client -> `frontend/api-client.md`。
- `store/**`、`stores/**`、`pinia`、`redux`、`zustand`、缓存/query 文件 -> `frontend/state.md`。
- `package.json`、Vite/Next/Nuxt/Webpack 配置 -> `commands.md`、`frontend/architecture.md`、`testing.md`。

后端示例：

- controllers/routes/handlers -> `backend/api.md`。
- services/modules/use-cases -> `backend/architecture.md`、`backend/coding.md`。
- entities/models/migrations/repositories/mappers -> `backend/database.md`。
- auth/security/middleware/permissions -> `backend/security.md`。
- jobs/queues/schedulers/workers -> `backend/jobs.md`。
- Docker/CI/env/deploy scripts -> `deployment.md`，必要时同步更新受影响的前端/后端 memory 文件。

混合或全局示例：

- README/docs/rules -> `project.md`、`workflow.md`、`commands.md`，或最具体的受影响 memory 文件。
- 架构原因、弃用方案、关键取舍 -> `decisions.md`。
- 已解决问题、重复踩坑风险、跨端问题 -> `incidents.md`。
- 测试配置和 spec helper -> `testing.md`。
- monorepo 包结构 -> `project.md`，以及对应的前端/后端 architecture 文件。

## Changelog 格式

最新记录放在最前。一条记录必须简洁：

```markdown
# Changelog

- 2026-06-20: sync - 新增 `/api/orders` 后更新后端 API 记忆，并精简过期端点说明。
- 2026-06-19: init - 根据现有仓库证据创建标准记忆结构。
```

超过 15 条后，如果旧上下文仍有价值，把它压缩到 `历史摘要（Historical Summary）`，不要继续保留为操作记录。
