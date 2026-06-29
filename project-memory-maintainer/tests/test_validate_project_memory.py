from __future__ import annotations

import importlib.util
import tempfile
import unittest
from pathlib import Path


SKILL_ROOT = Path(__file__).resolve().parents[1]
VALIDATOR_PATH = SKILL_ROOT / "scripts" / "validate_project_memory.py"

spec = importlib.util.spec_from_file_location("validate_project_memory", VALIDATOR_PATH)
validator = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(validator)


COMMON_FILES = [
    "AGENTS.md",
    "CLAUDE.md",
    ".memory/index.md",
    ".memory/project.md",
    ".memory/workflow.md",
    ".memory/commands.md",
    ".memory/testing.md",
    ".memory/history.md",
]

FRONTEND_FILES = [
    ".memory/frontend/overview.md",
    ".memory/frontend/api-client.md",
    ".memory/frontend/routes-state.md",
]

BACKEND_FILES = [
    ".memory/backend/overview.md",
    ".memory/backend/api-data.md",
    ".memory/backend/security-jobs.md",
]


def write(path: Path, content: str = "ok\n") -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def make_memory(root: Path, extra_files: list[str]) -> None:
    for relpath in COMMON_FILES + extra_files:
        if relpath == "AGENTS.md":
            write(root / relpath, "# 项目 Agent 指令\n\n见 `.memory/index.md`。\n")
        elif relpath == "CLAUDE.md":
            write(root / relpath, "# Project Instructions\n\nSee [AGENTS.md](./AGENTS.md).\n")
        elif relpath == ".memory/index.md":
            write(root / relpath, "# Memory Index\n\n- `project.md`\n")
        elif relpath == ".memory/history.md":
            write(
                root / relpath,
                "# History\n\n## 当前决策\n\n## 问题库\n\n## 最近变更\n",
            )
        else:
            write(root / relpath, f"# {Path(relpath).stem}\n")


class ValidateProjectMemoryTest(unittest.TestCase):
    def make_root(self) -> Path:
        temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(temp_dir.cleanup)
        return Path(temp_dir.name)

    def test_detects_frontend_project(self) -> None:
        root = self.make_root()
        write(root / "package.json", '{"dependencies":{"vue":"latest","vite":"latest"}}')
        write(root / "src" / "components" / "App.vue", "<template />\n")

        self.assertEqual(validator.detect_project_type(root), "frontend")

    def test_detects_backend_project(self) -> None:
        root = self.make_root()
        write(root / "pom.xml", "<project />\n")
        write(root / "src" / "main" / "java" / "demo" / "UserController.java", "class UserController {}\n")

        self.assertEqual(validator.detect_project_type(root), "backend")

    def test_detects_fullstack_project(self) -> None:
        root = self.make_root()
        write(root / "package.json", '{"dependencies":{"react":"latest","vite":"latest"}}')
        write(root / "pom.xml", "<project />\n")
        write(root / "src" / "components" / "App.jsx", "export default function App() {}\n")
        write(root / "src" / "main" / "java" / "demo" / "ApiController.java", "class ApiController {}\n")

        self.assertEqual(validator.detect_project_type(root), "fullstack")

    def test_detects_unknown_project(self) -> None:
        root = self.make_root()
        write(root / "README.md", "# Notes\n")

        self.assertEqual(validator.detect_project_type(root), "unknown")

    def test_frontend_memory_does_not_require_backend_files(self) -> None:
        root = self.make_root()
        write(root / "package.json", '{"dependencies":{"vue":"latest","vite":"latest"}}')
        make_memory(root, FRONTEND_FILES)

        result = validator.validate_project_memory(root)

        self.assertTrue(result["ok"])
        self.assertEqual(result["project_type"], "frontend")
        self.assertFalse(any("backend" in error for error in result["errors"]))

    def test_backend_memory_does_not_require_frontend_files(self) -> None:
        root = self.make_root()
        write(root / "pom.xml", "<project />\n")
        make_memory(root, BACKEND_FILES)

        result = validator.validate_project_memory(root)

        self.assertTrue(result["ok"])
        self.assertEqual(result["project_type"], "backend")
        self.assertFalse(any("frontend" in error for error in result["errors"]))

    def test_fullstack_memory_requires_both_domain_sets(self) -> None:
        root = self.make_root()
        write(root / "package.json", '{"dependencies":{"next":"latest"}}')
        write(root / "pom.xml", "<project />\n")
        make_memory(root, FRONTEND_FILES)

        result = validator.validate_project_memory(root)

        self.assertFalse(result["ok"])
        self.assertEqual(result["project_type"], "fullstack")
        self.assertIn(".memory/backend/overview.md", "\n".join(result["errors"]))

    def test_unknown_memory_requires_only_common_files(self) -> None:
        root = self.make_root()
        write(root / "README.md", "# Notes\n")
        make_memory(root, [])

        result = validator.validate_project_memory(root)

        self.assertTrue(result["ok"])
        self.assertEqual(result["project_type"], "unknown")

    def test_history_recent_changes_are_limited_to_five(self) -> None:
        root = self.make_root()
        write(root / "README.md", "# Notes\n")
        make_memory(root, [])
        write(
            root / ".memory" / "history.md",
            "# History\n\n"
            "## 当前决策\n\n"
            "## 问题库\n\n"
            "## 最近变更\n"
            "- 2026-06-29: sync - a\n"
            "- 2026-06-28: sync - b\n"
            "- 2026-06-27: sync - c\n"
            "- 2026-06-26: sync - d\n"
            "- 2026-06-25: sync - e\n"
            "- 2026-06-24: sync - f\n",
        )

        result = validator.validate_project_memory(root)

        self.assertFalse(result["ok"])
        self.assertEqual(result["history_recent_changes"], 6)
        self.assertIn("最近变更", "\n".join(result["errors"]))

    def test_old_structure_files_are_errors_in_strict_mode(self) -> None:
        root = self.make_root()
        write(root / "README.md", "# Notes\n")
        make_memory(root, [])
        write(root / ".memory" / "decisions.md", "# Decisions\n")

        result = validator.validate_project_memory(root, migration_mode=False)

        self.assertFalse(result["ok"])
        self.assertIn(".memory/decisions.md", "\n".join(result["errors"]))

    def test_old_structure_files_are_warnings_in_migration_mode(self) -> None:
        root = self.make_root()
        write(root / "README.md", "# Notes\n")
        make_memory(root, [])
        write(root / ".memory" / "decisions.md", "# Decisions\n")

        result = validator.validate_project_memory(root, migration_mode=True)

        self.assertTrue(result["ok"])
        self.assertIn(".memory/decisions.md", "\n".join(result["warnings"]))


if __name__ == "__main__":
    unittest.main()
