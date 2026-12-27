"""Command-line entry point for arch-guard-lite."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys

from .formatters import format_junit, format_markdown, format_sarif
from .rules import evaluate_rules, load_baseline, load_config, save_baseline
from .scanner import scan_repository


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Check module dependency boundaries without external dependencies.")
    parser.add_argument("--root", default=".", help="Repository root directory to scan.")
    parser.add_argument("--config", required=True, help="Path to JSON rules config file.")
    parser.add_argument("--baseline", help="Optional baseline JSON file of suppressed fingerprints.")
    parser.add_argument("--write-baseline", help="Write current violations to a baseline JSON file and exit 0.")
    parser.add_argument("--format", choices=("markdown", "junit", "sarif"), default="markdown")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    root = Path(args.root).resolve()
    config_path = Path(args.config)
    rules = load_config(config_path)
    edges = scan_repository(root)

    if args.write_baseline:
        all_violations = evaluate_rules(edges, rules)
        save_baseline(Path(args.write_baseline), all_violations)
        sys.stdout.write(f"Wrote {len(all_violations)} baseline entries to {args.write_baseline}\n")
        return 0

    baseline = load_baseline(Path(args.baseline)) if args.baseline else set()
    violations = evaluate_rules(edges, rules, baseline=baseline)

    if args.format == "sarif":
        sys.stdout.write(format_sarif(violations))
    elif args.format == "junit":
        sys.stdout.write(format_junit(violations))
    else:
        sys.stdout.write(format_markdown(violations))

    return 1 if violations else 0


if __name__ == "__main__":
    raise SystemExit(main())
