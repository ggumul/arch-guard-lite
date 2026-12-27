# arch-guard-lite

[![CI](https://github.com/ggumul/arch-guard-lite/actions/workflows/ci.yml/badge.svg)](https://github.com/ggumul/arch-guard-lite/actions/workflows/ci.yml)
![Zero Dependencies](https://img.shields.io/badge/dependencies-0-10b981)
![Python](https://img.shields.io/badge/python-%3E%3D3.11-38bdf8)

Zero-dependency Python static architecture boundary analyzer for TypeScript/JavaScript and Kotlin/Java codebases. Designed for gradual CI adoption with line-independent baseline fingerprints and SARIF 2.1.0, JUnit XML, and Markdown outputs.

Architecture case study: **[https://ggumul.com/en/work/code-guard-ci](https://ggumul.com/en/work/code-guard-ci)**

![Static Architecture Analyzer Flow](./assets/architecture.svg)

## Why Gradual Baseline Adoption

Large codebases rarely start clean. `arch-guard-lite` lets teams record existing violations once with `--write-baseline`, commit that file, and immediately block **new** boundary violations on every pull request without rewriting legacy modules first.

## Quick Start

```bash
# Scan example repository and emit SARIF 2.1.0
python3 -m arch_guard.cli --root examples/sample_repo --config examples/arch-guard.json --format sarif

# Capture current violations once
python3 -m arch_guard.cli --root . --config arch-guard.json --write-baseline arch-baseline.json

# Gate pull requests against new violations only
python3 -m arch_guard.cli --root . --config arch-guard.json --baseline arch-baseline.json --format junit
```

## Example Config

```json
{
  "rules": [
    {
      "id": "domain-no-infra",
      "from": ["src/domain/*.kt", "src/domain/*.java"],
      "forbid": ["com.example.infra.*", "org.springframework.*"],
      "message": "Domain layer must not depend on infrastructure or framework packages."
    }
  ]
}
```

## Tests

```bash
python3 -m unittest discover -s tests -v
```

## Related

- Full case study: https://ggumul.com/en/work/code-guard-ci
- Engineering portfolio: https://ggumul.com/en/work
