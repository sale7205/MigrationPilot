# MigrationPilot

**Compare Python APIs and preview keyword argument migrations.**

[Quickstart](#quickstart) · [Measured results](benchmark.json) · [Skill](plugin/skills/migration-pilot/SKILL.md) · [Source](plugin/engine.py) · [MIT](LICENSE)

## Quickstart

From this folder on macOS or Linux, run the bundled example.

```sh
./run benchmark
```

A client using the removed delay keyword failed against the updated API. The rewritten client ran successfully with timeout and retained the comment. The [fixture](plugin/checks.py) uses synthetic inputs. These checks exercise deterministic logic. They do not measure live model quality.

## Use your own data

```sh
./run diff old_api.py new_api.py
./run rename client.py api.call delay timeout migrated.py
```

Supports top-level functions and direct calls through module imports. Does not install upgrades or infer semantic equivalence. Dynamic imports, scope shadowing and indirect calls require review. Conflicting keywords and unpacked arguments block output. The optional new file must not exist.

## Codex skill and MCP server

```sh
codex plugin marketplace add "$PWD"
codex plugin add migration-pilot@migration-pilot-tools
```

Start a new session and ask the agent to use `$migration-pilot`. For another MCP client use the absolute path to `run` as the command and `["serve"]` as arguments. The MCP interface accepts structured data. File handling and local execution belong to the CLI. Your host model supplies the reasoning.

Use compare_api with old and new Python module text. Use migrate with source, qualified function name and explicitly approved old and new keyword names.

Compare signatures first. Confirm meaning and units from documentation or tests before selecting a mapping. Review the generated diff, blocked calls and aliases. Keep the original file and run the consumer tests against the target version. Report any calls that need manual review.

## Development

Use Python 3 with venv and pip or an existing uv installation. On first launch the script installs uv locally if needed. uv resolves a compatible Python runtime and installs the locked packages. Initial setup needs network access. No model key is required for the CLI.

```sh
./run test
./run benchmark
```

The tests exercise the benchmark, edge cases and a real client connected to the server over stdio. CI runs the suite on Linux and compares benchmark output with the committed report.
