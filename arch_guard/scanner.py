"""Lightweight import extraction for TypeScript/JavaScript and Kotlin/Java."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import re

TS_EXTENSIONS = {".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs"}
JVM_EXTENSIONS = {".kt", ".kts", ".java"}
DEFAULT_IGNORE_DIRS = {".git", "node_modules", "dist", "build", ".next", "__pycache__", "target"}

TS_IMPORT_RE = re.compile(
    r"""(?:import|export)\s+(?:type\s+)?(?:[^"'\n;]+?\s+from\s+)?["']([^"']+)["']|require\(\s*["']([^"']+)["']\s*\)"""
)
JVM_IMPORT_RE = re.compile(r"^\s*import\s+([A-Za-z0-9_.*]+)", re.MULTILINE)


@dataclass(frozen=True)
class ImportEdge:
    source_file: str
    target: str
    line: int
    language: str


def _line_of(text: str, index: int) -> int:
    return text.count("\n", 0, index) + 1


def extract_ts_imports(text: str, rel_path: str) -> list[ImportEdge]:
    edges: list[ImportEdge] = []
    for match in TS_IMPORT_RE.finditer(text):
        target = match.group(1) or match.group(2)
        if not target:
            continue
        edges.append(ImportEdge(rel_path, target, _line_of(text, match.start()), "typescript"))
    return edges


def extract_jvm_imports(text: str, rel_path: str) -> list[ImportEdge]:
    edges: list[ImportEdge] = []
    for match in JVM_IMPORT_RE.finditer(text):
        edges.append(ImportEdge(rel_path, match.group(1), _line_of(text, match.start()), "kotlin"))
    return edges


def scan_repository(root: Path, ignore_dirs: set[str] | None = None) -> list[ImportEdge]:
    skip = ignore_dirs if ignore_dirs is not None else DEFAULT_IGNORE_DIRS
    edges: list[ImportEdge] = []
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        if any(part in skip for part in path.relative_to(root).parts):
            continue
        ext = path.suffix.lower()
        if ext not in TS_EXTENSIONS and ext not in JVM_EXTENSIONS:
            continue
        rel = path.relative_to(root).as_posix()
        text = path.read_text(encoding="utf-8", errors="ignore")
        if ext in TS_EXTENSIONS:
            edges.extend(extract_ts_imports(text, rel))
        else:
            edges.extend(extract_jvm_imports(text, rel))
    return edges
