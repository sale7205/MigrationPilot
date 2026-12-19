![MigrationPilot — Python API migration previews](docs/banner.svg)

[![Checks](https://github.com/sale7205/MigrationPilot/actions/workflows/test.yml/badge.svg)](https://github.com/sale7205/MigrationPilot/actions/workflows/test.yml)
![Python](https://img.shields.io/badge/Python-3.12--3.14-376998)
[![MCP](https://img.shields.io/badge/MCP-stdio-246b64)](#codex-and-mcp)
[![MIT](https://img.shields.io/badge/license-MIT-56647a)](LICENSE)

Compare Python function signatures and preview a targeted keyword rename. MigrationPilot uses Python’s syntax tree to locate calls and edits only the selected keyword in the source.

[Quickstart](#quickstart) · [Benchmark](#benchmark) · [CLI](#cli) · [Codex and MCP](#codex-and-mcp) · [Source](plugin/engine.py)

## Quickstart

Run the self-contained example on macOS or Linux with Git and either uv or Python 3 with pip and venv.

```sh
git clone https://github.com/sale7205/MigrationPilot.git
cd MigrationPilot
./run benchmark
```

The first run downloads locked dependencies and sets up a local environment. The launcher installs uv locally if needed. The CLI works without a model or API key.

## Benchmark

### Can a keyword change leave comments intact?

The fixture changes the parameter of `api.call` from `delay` to `timeout`. The client imports the module as `a`. The approved rename produces this diff.

```diff
 import api as a
-assert a.call(delay=7)==7  # delay= stays here
+assert a.call(timeout=7)==7  # delay= stays here
```

Running the original client against the changed module exits with code **1**. The migrated client exits with **0**. The comment is unchanged. Confirm that the new parameter has compatible meaning and units before choosing a mapping.

[Raw JSON](benchmark.json) · [Reproduce the fixture](plugin/checks.py)

The benchmark uses synthetic inputs to test deterministic behavior. It does not measure model accuracy.

## CLI

```sh
./run diff old_api.py new_api.py
./run rename client.py api.call delay timeout migrated.py
```

Supports top-level functions and direct calls through module imports. Does not install upgrades or infer semantic equivalence. Dynamic imports, scope shadowing and indirect calls require review. Conflicting keywords and unpacked arguments block output. The optional new file must not exist.

## Codex and MCP

From the repository root, install the [Codex skill](plugin/skills/migration-pilot/SKILL.md) and its local MCP server together.

```sh
codex plugin marketplace add "$PWD"
codex plugin add migration-pilot@migration-pilot-tools
```

In a new session, try this prompt.

> Use `$migration-pilot` to compare these API versions, preview the approved keyword change and flag any calls that require manual review.

Use `compare_api` with old and new Python module text. Use `migrate` with source, qualified function name and explicitly approved old and new keyword names.

Other MCP clients can start the server over stdio with this configuration. Replace the path with the absolute location of your checkout.

```json
{
  "mcpServers": {
    "migration-pilot": {
      "command": "/absolute/path/to/MigrationPilot/run",
      "args": [
        "serve"
      ]
    }
  }
}
```

The MCP tools process structured inputs. Use the CLI for local files and the host model for interpretation.

## Development

```sh
./run test
./run benchmark > result.json
diff -u benchmark.json result.json
```

The [test suite](plugin/test_plugin.py) connects a real MCP client over stdio. [CI](.github/workflows/test.yml) also checks that the generated results match the committed benchmark on Linux.
