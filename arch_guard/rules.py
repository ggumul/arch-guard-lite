"""Rule matching, layer resolution, and baseline suppression."""

from __future__ import annotations

from dataclasses import dataclass
from fnmatch import fnmatch
import json
from pathlib import Path

from .scanner import ImportEdge


@dataclass(frozen=True)
class Rule:
    id: str
    from_globs: tuple[str, ...]
    forbid_globs: tuple[str, ...]
    message: str


@dataclass(frozen=True)
class RuleViolation:
    rule_id: str
    source_file: str
    target: str
    line: int
    message: str

    def fingerprint(self) -> str:
        return f"{self.rule_id}|{self.source_file}|{self.target}"


def load_config(path: Path) -> list[Rule]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    rules: list[Rule] = []
    for item in raw.get("rules", []):
        rules.append(
            Rule(
                id=str(item["id"]),
                from_globs=tuple(item.get("from", [])),
                forbid_globs=tuple(item.get("forbid", [])),
                message=str(item.get("message", "Forbidden dependency boundary")),
            )
        )
    return rules


def _matches_any(value: str, patterns: tuple[str, ...]) -> bool:
    return any(fnmatch(value, pat) for pat in patterns)


def evaluate_rules(
    edges: list[ImportEdge],
    rules: list[Rule],
    baseline: set[str] | None = None,
) -> list[RuleViolation]:
    ignored = baseline or set()
    violations: list[RuleViolation] = []
    for edge in edges:
        for rule in rules:
            if not _matches_any(edge.source_file, rule.from_globs):
                continue
            if not _matches_any(edge.target, rule.forbid_globs):
                continue
            v = RuleViolation(
                rule_id=rule.id,
                source_file=edge.source_file,
                target=edge.target,
                line=edge.line,
                message=rule.message,
            )
            if v.fingerprint() not in ignored:
                violations.append(v)
    return sorted(violations, key=lambda v: (v.rule_id, v.source_file, v.line, v.target))


def load_baseline(path: Path) -> set[str]:
    if not path.is_file():
        return set()
    data = json.loads(path.read_text(encoding="utf-8"))
    return set(data.get("suppressed", []))


def save_baseline(path: Path, violations: list[RuleViolation]) -> None:
    fingerprints = sorted({v.fingerprint() for v in violations})
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"suppressed": fingerprints}, indent=2) + "\n", encoding="utf-8")
