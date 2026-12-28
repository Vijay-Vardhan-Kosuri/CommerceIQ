#!/usr/bin/env python3
"""Report meaningful lines of code (LOC) separated by category.

Excludes blank lines, comment-only lines, generated files, migrations,
lockfiles, and third-party dependencies.
"""

from __future__ import annotations

import argparse
import json
from dataclasses import dataclass, asdict
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent

IGNORED_DIRS = {
    ".git",
    ".venv",
    "venv",
    "node_modules",
    "dist",
    "build",
    "__pycache__",
    ".pytest_cache",
    ".ruff_cache",
    ".mypy_cache",
    "htmlcov",
    "playwright-report",
    "test-results",
    "migrations",
    "artifacts",
}

IGNORED_FILES = {
    "package-lock.json",
    "pnpm-lock.yaml",
    "yarn.lock",
    "poetry.lock",
    "db.sqlite3",
    "coverage.xml",
}

CODE_EXTENSIONS = {
    ".py",
    ".ts",
    ".tsx",
    ".js",
    ".jsx",
    ".css",
    ".scss",
    ".sql",
    ".sh",
    ".yml",
    ".yaml",
}

DOC_EXTENSIONS = {".md", ".rst", ".txt"}


@dataclass
class CategoryStats:
    files: int = 0
    total_lines: int = 0
    meaningful_lines: int = 0


def is_comment_only(line: str, ext: str) -> bool:
    stripped = line.strip()
    if not stripped:
        return True
    if ext in {".py", ".sh", ".yml", ".yaml"}:
        return stripped.startswith("#")
    if ext in {".ts", ".tsx", ".js", ".jsx", ".css", ".scss"}:
        return stripped.startswith("//") or stripped.startswith("/*") or stripped.startswith("*") or stripped.endswith("*/")
    if ext == ".sql":
        return stripped.startswith("--")
    return False


def classify_path(rel_path: Path) -> str:
    parts = rel_path.parts
    if not parts:
        return "other"

    if rel_path.suffix.lower() in DOC_EXTENSIONS or parts[0] == "docs":
        return "documentation"

    is_test = (
        "tests" in parts
        or rel_path.name.startswith("test_")
        or ".test." in rel_path.name
        or ".spec." in rel_path.name
    )
    if is_test:
        return "tests"

    if parts[0] == "backend":
        return "backend_production"
    if parts[0] == "frontend":
        return "frontend_production"
    if parts[0] == "ml":
        return "ml_production"
    if parts[0] in {"infrastructure", "scripts", ".github"}:
        return "devops_scripts"
    if parts[0] == "datasets":
        return "datasets"

    return "other"


def count_file_lines(path: Path) -> tuple[int, int]:
    try:
        content = path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return 0, 0
    lines = content.splitlines()
    ext = path.suffix.lower()
    meaningful = sum(1 for line in lines if not is_comment_only(line, ext))
    return len(lines), meaningful


def scan_repository(root: Path) -> dict[str, CategoryStats]:
    stats: dict[str, CategoryStats] = {
        "backend_production": CategoryStats(),
        "frontend_production": CategoryStats(),
        "ml_production": CategoryStats(),
        "devops_scripts": CategoryStats(),
        "tests": CategoryStats(),
        "documentation": CategoryStats(),
        "datasets": CategoryStats(),
        "other": CategoryStats(),
    }

    for path in root.rglob("*"):
        if not path.is_file():
            continue
        rel = path.relative_to(root)
        if any(part in IGNORED_DIRS for part in rel.parts):
            continue
        if path.name in IGNORED_FILES:
            continue
        if path.suffix.lower() not in (CODE_EXTENSIONS | DOC_EXTENSIONS):
            continue

        category = classify_path(rel)
        total, meaningful = count_file_lines(path)
        bucket = stats[category]
        bucket.files += 1
        bucket.total_lines += total
        bucket.meaningful_lines += meaningful

    return stats


def main() -> None:
    parser = argparse.ArgumentParser(description="Count meaningful LOC across the platform.")
    parser.add_argument("--json", action="store_true", help="Output report as JSON")
    args = parser.parse_args()

    stats = scan_repository(ROOT_DIR)
    prod_categories = ["backend_production", "frontend_production", "ml_production", "devops_scripts"]
    prod_meaningful = sum(stats[c].meaningful_lines for c in prod_categories)
    prod_files = sum(stats[c].files for c in prod_categories)

    if args.json:
        payload = {
            "categories": {k: asdict(v) for k, v in stats.items()},
            "production_summary": {
                "files": prod_files,
                "meaningful_lines": prod_meaningful,
            },
        }
        print(json.dumps(payload, indent=2))
        return

    print("=== E-Commerce Analytics Platform LOC Report ===")
    print(f"{'Category':<24} {'Files':>8} {'Total LOC':>12} {'Meaningful LOC':>16}")
    print("-" * 64)
    for name, bucket in stats.items():
        print(f"{name:<24} {bucket.files:>8} {bucket.total_lines:>12} {bucket.meaningful_lines:>16}")
    print("-" * 64)
    print(f"{'PRODUCTION SOURCE TOTAL':<24} {prod_files:>8} {'-':>12} {prod_meaningful:>16}")


if __name__ == "__main__":
    main()
