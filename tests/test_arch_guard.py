from pathlib import Path
import json
import tempfile
import unittest
import xml.etree.ElementTree as ET

from arch_guard.cli import main
from arch_guard.formatters import format_junit, format_markdown, format_sarif
from arch_guard.rules import Rule, evaluate_rules, load_baseline, load_config, save_baseline
from arch_guard.scanner import extract_jvm_imports, extract_ts_imports, scan_repository


class ArchGuardTests(unittest.TestCase):
    def test_extract_ts_imports_handles_import_export_require(self):
        code = """
import { a } from "./alpha";
import type { B } from "../types/b";
export { c } from "@pkg/c";
const d = require("pg");
"""
        edges = extract_ts_imports(code, "src/ui/a.ts")
        targets = [e.target for e in edges]
        self.assertEqual(targets, ["./alpha", "../types/b", "@pkg/c", "pg"])
        self.assertEqual(edges[0].line, 2)

    def test_extract_jvm_imports_handles_kotlin_and_java(self):
        code = """
package com.example.domain

import com.example.infra.Repo
import org.springframework.stereotype.Service
"""
        edges = extract_jvm_imports(code, "src/domain/Order.kt")
        self.assertEqual([e.target for e in edges], ["com.example.infra.Repo", "org.springframework.stereotype.Service"])

    def test_scan_repository_skips_ignored_directories(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "src/ui").mkdir(parents=True)
            (root / "node_modules/pkg").mkdir(parents=True)
            (root / "src/ui/view.ts").write_text('import x from "../db/pool";\n', encoding="utf-8")
            (root / "node_modules/pkg/index.js").write_text('import y from "pg";\n', encoding="utf-8")
            edges = scan_repository(root)
            self.assertEqual(len(edges), 1)
            self.assertEqual(edges[0].source_file, "src/ui/view.ts")

    def test_evaluate_rules_detects_violations(self):
        edges = scan_repository(Path("examples/sample_repo"))
        rules = load_config(Path("examples/arch-guard.json"))
        violations = evaluate_rules(edges, rules)
        self.assertEqual([v.rule_id for v in violations], ["domain-no-infra", "ui-no-db"])

    def test_evaluate_rules_respects_baseline_suppression(self):
        edges = scan_repository(Path("examples/sample_repo"))
        rules = load_config(Path("examples/arch-guard.json"))
        initial = evaluate_rules(edges, rules)
        with tempfile.TemporaryDirectory() as tmp:
            bp = Path(tmp) / "baseline.json"
            save_baseline(bp, initial)
            suppressed = load_baseline(bp)
            self.assertEqual(evaluate_rules(edges, rules, baseline=suppressed), [])

    def test_new_violation_still_fails_with_baseline(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "src/ui").mkdir(parents=True)
            (root / "src/ui/old.ts").write_text('import { a } from "../db/old";\n', encoding="utf-8")
            rules = [Rule("ui-no-db", ("src/ui/*.ts",), ("*/db/*",), "No direct DB")]
            bp = root / "baseline.json"
            save_baseline(bp, evaluate_rules(scan_repository(root), rules))
            (root / "src/ui/new.ts").write_text('import { b } from "../db/new";\n', encoding="utf-8")
            remaining = evaluate_rules(scan_repository(root), rules, baseline=load_baseline(bp))
            self.assertEqual(len(remaining), 1)
            self.assertEqual(remaining[0].source_file, "src/ui/new.ts")

    def test_format_markdown_clean_and_violations(self):
        self.assertIn("No boundary violations", format_markdown([]))
        edges = scan_repository(Path("examples/sample_repo"))
        violations = evaluate_rules(edges, load_config(Path("examples/arch-guard.json")))
        md = format_markdown(violations)
        self.assertIn("domain-no-infra", md)
        self.assertIn("ui-no-db", md)

    def test_format_junit_valid_xml_both_states(self):
        empty_xml = ET.fromstring(format_junit([]))
        self.assertEqual(empty_xml.attrib["failures"], "0")
        edges = scan_repository(Path("examples/sample_repo"))
        violations = evaluate_rules(edges, load_config(Path("examples/arch-guard.json")))
        fail_xml = ET.fromstring(format_junit(violations))
        self.assertEqual(fail_xml.attrib["failures"], "2")

    def test_format_sarif_v210_structure(self):
        edges = scan_repository(Path("examples/sample_repo"))
        violations = evaluate_rules(edges, load_config(Path("examples/arch-guard.json")))
        sarif = json.loads(format_sarif(violations))
        self.assertEqual(sarif["version"], "2.1.0")
        self.assertEqual(len(sarif["runs"][0]["results"]), 2)
        self.assertEqual(sarif["runs"][0]["tool"]["driver"]["name"], "arch-guard-lite")

    def test_cli_exit_code_1_on_violation(self):
        rc = main(["--root", "examples/sample_repo", "--config", "examples/arch-guard.json", "--format", "sarif"])
        self.assertEqual(rc, 1)

    def test_cli_write_and_apply_baseline_exits_0(self):
        with tempfile.TemporaryDirectory() as tmp:
            bp = str(Path(tmp) / "b.json")
            self.assertEqual(
                main(["--root", "examples/sample_repo", "--config", "examples/arch-guard.json", "--write-baseline", bp]),
                0,
            )
            self.assertEqual(
                main(["--root", "examples/sample_repo", "--config", "examples/arch-guard.json", "--baseline", bp, "--format", "junit"]),
                0,
            )

    def test_load_baseline_returns_empty_when_missing(self):
        self.assertEqual(load_baseline(Path("does-not-exist.json")), set())

    def test_fingerprint_is_deterministic_across_line_moves(self):
        r = Rule("r1", ("*.ts",), ("pg",), "msg")
        v1 = evaluate_rules(extract_ts_imports('import x from "pg";\n', "a.ts"), [r])[0]
        v2 = evaluate_rules(extract_ts_imports('\n\nimport x from "pg";\n', "a.ts"), [r])[0]
        self.assertEqual(v1.fingerprint(), v2.fingerprint())


if __name__ == "__main__":
    unittest.main()
