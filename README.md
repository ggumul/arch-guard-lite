# arch-guard-lite

[![CI](https://github.com/ggumul/arch-guard-lite/actions/workflows/ci.yml/badge.svg)](https://github.com/ggumul/arch-guard-lite/actions/workflows/ci.yml)
![Zero Dependencies](https://img.shields.io/badge/dependencies-0-10b981)
![Python](https://img.shields.io/badge/python-%3E%3D3.11-38bdf8)

Check whether a file imports a module your project rules forbid. This lightweight Python tool matches import text against patterns in TypeScript, JavaScript, Kotlin and Java files. It does not compile the project or resolve aliases.

## Run the sample

1. On this repository’s main page, choose **Code → Download ZIP** and extract the archive.
2. Open a terminal in the folder containing both `arch_guard` and `examples`. Run `python3 --version` and check for Python 3.11 or newer. The sample runs from source with the standard library. No pip install or TypeScript build is required.
3. In Bash, paste the whole command below, including the backslashes. It reads the examples without changing them.

```bash
python3 -m arch_guard.cli \
  --root examples/sample_repo \
  --config examples/arch-guard.json \
  --format markdown
```

## Read the TypeScript finding

Line 1 of `examples/sample_repo/src/ui/OrderCard.ts` imports a database client directly.

```ts
import { query } from "../db/client";
```

The sample rule `ui-no-db` matches `src/ui/*.ts` and forbids `*/db/*`. Look for this row in the Markdown report.

| Rule | File | Line | Target |
| --- | --- | ---: | --- |
| ui-no-db | `src/ui/OrderCard.ts` | 1 | `../db/client` |

The full sample reports **two findings**. The other is a Kotlin import in `Order.kt`. For this sample, exit code **1** means the scan found violations. A clean scan exits with **0**.

## Save a SARIF report

Use a fresh output filename to avoid overwriting an existing file.

```bash
python3 -m arch_guard.cli \
  --root examples/sample_repo \
  --config examples/arch-guard.json \
  --format sarif > sample.sarif
```

Open `sample.sarif` as text. The SARIF 2.1.0 JSON contains the same two results, including `"ruleId": "ui-no-db"`. The command still exits with 1. Markdown is the default. JUnit XML is also available.

![Static Architecture Analyzer Flow](./assets/architecture.svg)

## Track new violations in CI

To try a baseline, run these commands in the same folder. The first writes two entries to a new file (choose a fresh filename if it exists). The second reports no new violations and exits with code 0.

```bash
python3 -m arch_guard.cli \
  --root examples/sample_repo \
  --config examples/arch-guard.json \
  --write-baseline arch-baseline.json
python3 -m arch_guard.cli \
  --root examples/sample_repo \
  --config examples/arch-guard.json \
  --baseline arch-baseline.json \
  --format junit
```

For your own project, change `--root`, adapt the rule paths to that root and review the findings before creating a separate baseline.

## Optional rule for Kotlin and Java

This rule checks imports in Kotlin and Java domain files matching the two paths below. Keep the supplied two-rule file for the walkthrough.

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

## Contributing and reuse

[Open an issue](https://github.com/ggumul/arch-guard-lite/issues) with the commit, command, expected result and actual result. Include a small rule and a fictional source file with its relative path. For a fix, include a regression test in your pull request.

Use fictional examples only. Keep personal information, customer data, private code and logs out of issues and pull requests. For security concerns, email ggumul.dev@gmail.com with just the project name and a general description. Do not post details publicly or send attachments.

The [MIT license](./LICENSE) requires you to keep the copyright and permission notices in copies or substantial portions of the software.

## Related

[More projects](https://github.com/ggumul) · [Developer](https://github.com/ggumul-dev) · [Ggumul Dev Studio](https://ggumul.com/en)

- Separate engineering project with its own tests and rollout process: https://ggumul.com/en/work/code-guard-ci
- Engineering portfolio: https://ggumul.com/en/work

## More from Ggumul

[Browser games](https://games.ggumul.com/en/games) · [YouTube channel](https://www.youtube.com/@ggumulgames?utm_source=github&utm_medium=profile)
