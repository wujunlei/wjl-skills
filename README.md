# wjl-skills

个人维护的 Claude Code / Codex 技能集合。

## 技能列表

### project-memory-maintainer

初始化、修复、压缩或同步项目级记忆。支持 Claude Code 和 Codex 双端。

- 生成 `AGENTS.md` + `.memory/` 标准记忆结构
- 生成 `CLAUDE.md` 指向 `AGENTS.md`（Claude Code 兼容）
- 按 `git diff` 增量同步，自动合并、去重、精简
- 行数限制校验（AGENTS.md ≤ 200，.memory 文件 ≤ 500）

详细文档见 `project-memory-maintainer/SKILL.md`。

## 安装

```bash
# 克隆到 Claude Code skills 目录
git clone https://github.com/wujunlei/wjl-skills.git ~/.claude/skills/

# 或 Codex skills 目录
git clone https://github.com/wujunlei/wjl-skills.git ~/.codex/skills/
```

## 许可

MIT
