#!/usr/bin/env python3
"""校验 project-memory-maintainer 使用的项目记忆结构。"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path


COMMON_MEMORY_FILES = [
    ".memory/index.md",
    ".memory/project.md",
    ".memory/workflow.md",
    ".memory/commands.md",
    ".memory/testing.md",
    ".memory/history.md",
]

FRONTEND_MEMORY_FILES = [
    ".memory/frontend/overview.md",
    ".memory/frontend/api-client.md",
    ".memory/frontend/routes-state.md",
]

BACKEND_MEMORY_FILES = [
    ".memory/backend/overview.md",
    ".memory/backend/api-data.md",
    ".memory/backend/security-jobs.md",
]

OLD_STRUCTURE_FILES = [
    ".memory/structure.md",
    ".memory/decisions.md",
    ".memory/incidents.md",
    ".memory/changelog.md",
    ".memory/frontend/architecture.md",
    ".memory/frontend/coding.md",
    ".memory/frontend/state.md",
    ".memory/frontend/routes.md",
    ".memory/frontend/known-issues.md",
    ".memory/backend/architecture.md",
    ".memory/backend/coding.md",
    ".memory/backend/api.md",
    ".memory/backend/database.md",
    ".memory/backend/security.md",
    ".memory/backend/jobs.md",
    ".memory/backend/known-issues.md",
]

LINE_LIMITS = {
    "AGENTS.md": 120,
    "CLAUDE.md": 5,
    ".memory/index.md": 120,
    ".memory/project.md": 160,
    ".memory/workflow.md": 180,
    ".memory/commands.md": 180,
    ".memory/testing.md": 160,
    ".memory/history.md": 180,
    "domain": 180,
}

HISTORY_DECISION_LIMIT = 8
HISTORY_INCIDENT_LIMIT = 8
HISTORY_RECENT_CHANGE_LIMIT = 5

FRONTEND_PACKAGE_HINTS = {
    "vite",
    "next",
    "nuxt",
    "vue",
    "react",
    "svelte",
    "angular",
    "@angular/core",
}

BACKEND_PACKAGE_HINTS = {
    "express",
    "fastify",
    "nest",
    "@nestjs/core",
    "koa",
    "prisma",
    "drizzle-orm",
}

_RECENT_CHANGE_RE = re.compile(r"^\s*[-*]\s+\d{4}-\d{2}-\d{2}\b")
_DECISION_RE = re.compile(r"^\s*[-*]\s+DEC-\d+\b")
_INCIDENT_RE = re.compile(r"^\s*[-*]\s+INC-\d+\b")


def count_lines(path: Path) -> int:
    text = path.read_text(encoding="utf-8")
    if text == "":
        return 0
    return len(text.splitlines())


def read_json_dependencies(package_json: Path) -> set[str]:
    if not package_json.exists():
        return set()
    try:
        data = json.loads(package_json.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return set()
    names: set[str] = set()
    for key in ("dependencies", "devDependencies", "peerDependencies"):
        section = data.get(key)
        if isinstance(section, dict):
            names.update(section.keys())
    return names


def path_exists_any(root: Path, candidates: list[str]) -> bool:
    return any((root / candidate).exists() for candidate in candidates)


def has_glob(root: Path, patterns: list[str]) -> bool:
    return any(next(root.glob(pattern), None) is not None for pattern in patterns)


def score_frontend(root: Path) -> int:
    deps = read_json_dependencies(root / "package.json")
    score = 0
    if deps & FRONTEND_PACKAGE_HINTS:
        score += 2
    if path_exists_any(root, ["src/pages", "src/views", "src/components", "app", "pages", "router", "stores"]):
        score += 1
    if has_glob(root, ["vite.config.*", "next.config.*", "nuxt.config.*", "webpack.config.*"]):
        score += 1
    if deps & {"vitest", "playwright", "cypress"}:
        score += 1
    return score


def score_backend(root: Path) -> int:
    deps = read_json_dependencies(root / "package.json")
    score = 0
    if path_exists_any(root, ["pom.xml", "build.gradle", "go.mod", "Cargo.toml", "pyproject.toml", "requirements.txt", "Gemfile"]):
        score += 2
    if has_glob(root, ["**/controller", "**/service", "**/repository", "**/entity", "**/mapper", "**/migration", "**/routes", "**/handlers"]):
        score += 1
    if has_glob(root, ["**/*Controller.*", "**/*Service.*", "**/migrations/*", "**/scheduler*", "**/jobs/*", "**/workers/*"]):
        score += 1
    if path_exists_any(root, ["Dockerfile", "docker-compose.yml", "compose.yml"]):
        score += 1
    if deps & BACKEND_PACKAGE_HINTS:
        score += 2
    return score


def detect_project_type(project_root: str | Path) -> str:
    root = Path(project_root).expanduser().resolve()
    frontend_score = score_frontend(root)
    backend_score = score_backend(root)
    has_frontend = frontend_score >= 2
    has_backend = backend_score >= 2
    if has_frontend and has_backend:
        return "fullstack"
    if has_frontend:
        return "frontend"
    if has_backend:
        return "backend"
    return "unknown"


def required_memory_files(project_type: str) -> list[str]:
    files = list(COMMON_MEMORY_FILES)
    if project_type in {"frontend", "fullstack"}:
        files.extend(FRONTEND_MEMORY_FILES)
    if project_type in {"backend", "fullstack"}:
        files.extend(BACKEND_MEMORY_FILES)
    return files


def line_limit_for(relpath: str) -> int:
    if relpath.startswith(".memory/frontend/") or relpath.startswith(".memory/backend/"):
        return LINE_LIMITS["domain"]
    return LINE_LIMITS.get(relpath, LINE_LIMITS["domain"])


def count_matching_lines(path: Path, pattern: re.Pattern[str]) -> int:
    if not path.exists():
        return 0
    return sum(1 for line in path.read_text(encoding="utf-8").splitlines() if pattern.match(line))


def count_history_records(path: Path) -> dict[str, int]:
    return {
        "decisions": count_matching_lines(path, _DECISION_RE),
        "incidents": count_matching_lines(path, _INCIDENT_RE),
        "recent_changes": count_matching_lines(path, _RECENT_CHANGE_RE),
    }


def validate_project_memory(project_root: str | Path, migration_mode: bool = False) -> dict:
    root = Path(project_root).expanduser().resolve()
    errors: list[str] = []
    warnings: list[str] = []
    checked_files: dict[str, int] = {}
    project_type = detect_project_type(root)

    agents_path = root / "AGENTS.md"
    if not agents_path.exists():
        errors.append("缺少必需文件：AGENTS.md")
    else:
        line_count = count_lines(agents_path)
        checked_files["AGENTS.md"] = line_count
        if line_count > LINE_LIMITS["AGENTS.md"]:
            errors.append(f"AGENTS.md 超过 {LINE_LIMITS['AGENTS.md']} 行：{line_count}")
        if ".memory/index.md" not in agents_path.read_text(encoding="utf-8"):
            warnings.append("AGENTS.md 未明确指向 .memory/index.md")

    claude_path = root / "CLAUDE.md"
    if not claude_path.exists():
        errors.append("缺少必需文件：CLAUDE.md")
    else:
        line_count = count_lines(claude_path)
        checked_files["CLAUDE.md"] = line_count
        if line_count > LINE_LIMITS["CLAUDE.md"]:
            errors.append(f"CLAUDE.md 超过 {LINE_LIMITS['CLAUDE.md']} 行：{line_count}")
        if "AGENTS.md" not in claude_path.read_text(encoding="utf-8"):
            warnings.append("CLAUDE.md 未指向 AGENTS.md")

    for relpath in required_memory_files(project_type):
        path = root / relpath
        if not path.exists():
            errors.append(f"缺少必需文件：{relpath}")
            continue
        line_count = count_lines(path)
        checked_files[relpath] = line_count
        limit = line_limit_for(relpath)
        if line_count > limit:
            errors.append(f"{relpath} 超过 {limit} 行：{line_count}")

    for relpath in OLD_STRUCTURE_FILES:
        if (root / relpath).exists():
            message = f"发现旧结构文件：{relpath}；应迁移到新记忆结构"
            if migration_mode:
                warnings.append(message)
            else:
                errors.append(message)

    history_counts = count_history_records(root / ".memory" / "history.md")
    if history_counts["decisions"] > HISTORY_DECISION_LIMIT:
        errors.append(f".memory/history.md 当前决策有 {history_counts['decisions']} 条；最多 {HISTORY_DECISION_LIMIT} 条")
    if history_counts["incidents"] > HISTORY_INCIDENT_LIMIT:
        errors.append(f".memory/history.md 问题库有 {history_counts['incidents']} 条；最多 {HISTORY_INCIDENT_LIMIT} 条")
    if history_counts["recent_changes"] > HISTORY_RECENT_CHANGE_LIMIT:
        errors.append(f".memory/history.md 最近变更有 {history_counts['recent_changes']} 条；最多 {HISTORY_RECENT_CHANGE_LIMIT} 条")

    return {
        "project_root": str(root),
        "project_type": project_type,
        "ok": not errors,
        "errors": errors,
        "warnings": warnings,
        "checked_files": checked_files,
        "history_decisions": history_counts["decisions"],
        "history_incidents": history_counts["incidents"],
        "history_recent_changes": history_counts["recent_changes"],
        "migration_mode": migration_mode,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="校验 AGENTS.md、CLAUDE.md 与 .memory 的项目记忆结构和质量预算。",
        add_help=False,
        usage="validate_project_memory.py [-h] [--pretty] [--migration-mode] [project_root]",
    )
    parser.add_argument("-h", "--help", action="help", help="显示帮助信息并退出。")
    parser._positionals.title = "位置参数"
    parser._optionals.title = "选项"
    parser.add_argument("project_root", nargs="?", default=".", help="要校验的项目根目录。")
    parser.add_argument("--pretty", action="store_true", help="输出带缩进的 JSON。")
    parser.add_argument("--migration-mode", action="store_true", help="迁移旧结构时把旧文件作为 warning，而不是 error。")
    args = parser.parse_args(argv)

    result = validate_project_memory(args.project_root, migration_mode=args.migration_mode)
    indent = 2 if args.pretty else None
    print(json.dumps(result, ensure_ascii=False, indent=indent))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
