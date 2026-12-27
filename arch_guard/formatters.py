"""Output formatters: Markdown, JUnit XML, and SARIF 2.1.0."""

from __future__ import annotations

import json
import xml.etree.ElementTree as ET

from .rules import RuleViolation


def format_markdown(violations: list[RuleViolation]) -> str:
    if not violations:
        return "# Architecture Check\n\nNo boundary violations found.\n"
    lines = [
        "# Architecture Check",
        "",
        f"Found **{len(violations)}** boundary violation(s):",
        "",
        "| Rule | File | Line | Target | Message |",
        "| --- | --- | ---: | --- | --- |",
    ]
    for v in violations:
        lines.append(f"| {v.rule_id} | `{v.source_file}` | {v.line} | `{v.target}` | {v.message} |")
    return "\n".join(lines) + "\n"


def format_junit(violations: list[RuleViolation]) -> str:
    suite = ET.Element(
        "testsuite",
        attrib={"name": "arch-guard-lite", "tests": str(max(len(violations), 1)), "failures": str(len(violations))},
    )
    if not violations:
        ET.SubElement(suite, "testcase", attrib={"classname": "arch-guard-lite", "name": "boundaries"})
    else:
        for v in violations:
            tc = ET.SubElement(
                suite,
                "testcase",
                attrib={"classname": v.rule_id, "name": f"{v.source_file}:{v.line} -> {v.target}"},
            )
            failure = ET.SubElement(tc, "failure", attrib={"message": v.message})
            failure.text = f"{v.rule_id}: {v.source_file}:{v.line} imports forbidden target {v.target}"
    return '<?xml version="1.0" encoding="UTF-8"?>\n' + ET.tostring(suite, encoding="unicode") + "\n"


def format_sarif(violations: list[RuleViolation]) -> str:
    rules_map: dict[str, dict[str, object]] = {}
    results = []
    for v in violations:
        rules_map.setdefault(
            v.rule_id,
            {"id": v.rule_id, "shortDescription": {"text": v.message}},
        )
        results.append(
            {
                "ruleId": v.rule_id,
                "level": "error",
                "message": {"text": f"{v.message}: {v.target}"},
                "locations": [
                    {
                        "physicalLocation": {
                            "artifactLocation": {"uri": v.source_file},
                            "region": {"startLine": v.line},
                        }
                    }
                ],
                "partialFingerprints": {"boundary": v.fingerprint()},
            }
        )
    doc = {
        "$schema": "https://json.schemastore.org/sarif-2.1.0.json",
        "version": "2.1.0",
        "runs": [
            {
                "tool": {
                    "driver": {
                        "name": "arch-guard-lite",
                        "version": "1.0.0",
                        "rules": list(rules_map.values()),
                    }
                },
                "results": results,
            }
        ],
    }
    return json.dumps(doc, indent=2) + "\n"
