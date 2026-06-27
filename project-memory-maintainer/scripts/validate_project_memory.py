#!/usr/bin/env python3
"""校验 project-memory-maintainer 使用的项目记忆结构。"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path


REQUIRED_MEMORY_FILES = [
    ".memory/structure.md",
    ".memory/index.md",
    ".memory/project.md",
    ".memory/decisions.md",
    ".memory/workflow.md",
    ".memory/commands.md",
    ".memory/testing.md",
    ".memory/deployment.md",
    ".memory/changelog.md",
    ".memory/incidents.md",
    ".memory/frontend/architecture.md",
    ".memory/frontend/coding.md",
    ".memory/frontend/api-client.md",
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

AGENTS_LINE_LIMIT = 200
MEMORY_LINE_LIMIT = 500
CHANGELOG_RECORD_LIMIT = 15

_CHANGELOG_RECORD_RE = re.compile(
    r"^\s*(?:[-*]\s+|\d+[.)]\s+|#{2,6}\s+)\d{4}-\d{2}-\d{2}\b"
)


def count_lines(path: Path) -> int:
    text = path.read_text(encoding="utf-8")
    if text == "":
        return 0
    return len(text.splitlines())


def count_changelog_records(path: Path) -> int:
    if not path.exists():
        return 0
    return sum(1 for line in path.read_text(encoding="utf-8").splitlines() if _CHANGELOG_RECORD_RE.match(line))


def validate_project_memory(project_root: str | Path) -> dict:
    root = Path(project_root).expanduser().resolve()
    errors: list[str] = []
    warnings: list[str] = []
    checked_files: dict[str, int] = {}

    agents_path = root / "AGENTS.md"
    if not agents_path.exists():
        errors.append("缺少必需文件：AGENTS.md")
    else:
        line_count = count_lines(agents_path)
        checked_files["AGENTS.md"] = line_count
        if line_count > AGENTS_LINE_LIMIT:
            errors.append(f"AGENTS.md 超过 {AGENTS_LINE_LIMIT} 行：{line_count}")
        agents_text = agents_path.read_text(encoding="utf-8")
        if ".memory/index.md" not in agents_text:
            warnings.append("AGENTS.md 未明确指向 .memory/index.md 作为记忆入口")

    for relpath in REQUIRED_MEMORY_FILES:
        path = root / relpath
        if not path.exists():
            errors.append(f"缺少必需文件：{relpath}")
            continue

        line_count = count_lines(path)
        checked_files[relpath] = line_count
        if line_count > MEMORY_LINE_LIMIT:
            errors.append(f"{relpath} 超过 {MEMORY_LINE_LIMIT} 行：{line_count}")

    changelog_path = root / ".memory" / "changelog.md"
    changelog_records = count_changelog_records(changelog_path)
    if changelog_records > CHANGELOG_RECORD_LIMIT:
        errors.append(
            f".memory/changelog.md 有 {changelog_records} 条操作记录；只保留最近 {CHANGELOG_RECORD_LIMIT} 条"
        )

    return {
        "project_root": str(root),
        "ok": not errors,
        "errors": errors,
        "warnings": warnings,
        "checked_files": checked_files,
        "changelog_records": changelog_records,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="校验 AGENTS.md 与 .memory 的项目记忆结构和行数限制。",
        add_help=False,
        usage="validate_project_memory.py [-h] [--pretty] [project_root]",
    )
    parser.add_argument("-h", "--help", action="help", help="显示帮助信息并退出。")
    parser._positionals.title = "位置参数"
    parser._optionals.title = "选项"
    parser.add_argument("project_root", nargs="?", default=".", help="要校验的项目根目录。")
    parser.add_argument("--pretty", action="store_true", help="输出带缩进的 JSON。")
    args = parser.parse_args(argv)

    result = validate_project_memory(args.project_root)
    indent = 2 if args.pretty else None
    print(json.dumps(result, ensure_ascii=False, indent=indent))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
