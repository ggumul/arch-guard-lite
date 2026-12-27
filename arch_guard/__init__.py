"""Zero-dependency static architecture boundary analyzer."""

from .rules import Rule, RuleViolation, evaluate_rules, load_baseline, load_config, save_baseline
from .scanner import ImportEdge, scan_repository
from .formatters import format_junit, format_markdown, format_sarif

__all__ = [
    "ImportEdge",
    "Rule",
    "RuleViolation",
    "evaluate_rules",
    "format_junit",
    "format_markdown",
    "format_sarif",
    "load_baseline",
    "load_config",
    "save_baseline",
    "scan_repository",
]
