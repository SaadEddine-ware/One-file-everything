<p align="center">
  <img src="./assets/one-file-everything-banner.svg" alt="One-File Everything: a single Python file with a database, ORM, HTTP server, CLI, formatter, debugger, and CI simulator" width="100%">
</p>

<p align="center">
  <strong>An entire development toolkit in one dependency-free Python file.</strong>
</p>

<p align="center">
  <img alt="Version 1.0.0" src="https://img.shields.io/badge/version-v1.0.0-00ffcc?style=for-the-badge&labelColor=0d1117">
  <img alt="Python 3.9+" src="https://img.shields.io/badge/python-3.9%2B-28c840?style=for-the-badge&labelColor=0d1117">
  <img alt="Zero dependencies" src="https://img.shields.io/badge/dependencies-stdlib%20only-febc2e?style=for-the-badge&labelColor=0d1117">
  <img alt="License GPL-3.0" src="https://img.shields.io/badge/license-GPL--3.0-ff2e88?style=for-the-badge&labelColor=0d1117">
  <img alt="Experimental" src="https://img.shields.io/badge/status-experimental-8b949e?style=for-the-badge&labelColor=0d1117">
</p>

<p align="center">
  <a href="#overview">Overview</a> •
  <a href="#what-it-does">What it does</a> •
  <a href="#install">Install</a> •
  <a href="#usage">Usage</a> •
  <a href="#web-api">Web API</a> •
  <a href="#behavior-notes">Behavior notes</a> •
  <a href="#troubleshooting">Troubleshooting</a> •
  <a href="#development">Development</a>
</p>

---

## Overview

**One-File Everything** is a single Python file that packs a SQLite database, annotation-based ORM, threaded HTTP server with a small dashboard, command shell, indentation formatter, trace-based debugger, and simulated CI/package manager into `everything.py`. It uses only the standard library.

It is a demonstration and learning project: a way to see how these pieces fit together in a compact, readable file. The pipeline and package manager are simulations, and the HTTP server is intended for local experiments rather than production traffic.

<p align="center">
  <img src="./assets/one-file-everything-demo.svg" alt="Terminal demo of the built-in test runner, local HTTP server, and health endpoint" width="900">
</p>

<details>
<summary><strong>Text transcript</strong></summary>

```text
$ everything test
  TestEverything.test_db_create ... ok
  TestEverything.test_orm ... ok
  5 passed, 0 failed

$ everything serve 8080
  Server at http://localhost:8080

$ curl http://localhost:8080/api/health
  {"status": "ok", "time": "..."}
```

</details>

## What it does

- **Database** - SQLite wrapper with `journal_mode=WAL` and dict results.
- **ORM** - annotation-based models with `create_table()`, `save()`, and `all()`.
- **Web server** - threaded `http.server` with REST endpoints and a single-page dashboard.
- **CLI** - `cmd.Cmd` shell for SQL queries, scaffolding, formatting, debugging, and simulations.
- **Formatter** - simple Python indentation fixer based on block delimiters.
- **Debugger** - step/breakpoint/print loop built on `sys.settrace()`.
- **CI simulator** - staged lint, test, build, and deploy output with an environment argument.
- **Package manager** - in-memory install/list/search/remove over a fixed package list.
- **Built-in tests** - a tiny custom test runner invoked with `everything test`.

## Why use it

- **Demonstration** - shows how much can fit into one file with no third-party packages.
- **Learning** - the code is a compact tour of SQLite, ORMs, HTTP handlers, and CLI design.
- **Quick prototyping** - start a local server and database with no install step beyond Python.
- **Zero setup** - run `python everything.py` directly from a checkout.

## Install

### Requirements

| Requirement | Details |
|---|---|
| Python | 3.9+ (`requires-python` in `pyproject.toml`) |
| Dependencies | None at runtime; standard library only |
| Package index | Not currently published on PyPI; install from source |

### From source

```bash
git clone https://github.com/SaadEddine-ware/One-file-everything.git
cd One-file-everything
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
python -m pip install -e .
everything
```

Without installing, run the file directly:

```bash
python everything.py
```

Verify with:

```bash
python everything.py test
```

## Usage

Commands can be passed as arguments or typed into the interactive shell (`everything` with no arguments).

| Command | Description | Example |
|---|---|---|
| `serve [port]` | Start the HTTP server on port 8080 by default | `everything serve 8080` |
| `query <sql>` | Run a SQL query through the CLI | `query SELECT * FROM everything` |
| `test` | Run the built-in test suite | `everything test` |
| `format <file>` | Rewrite a Python file with normalized indentation | `everything format main.py` |
| `gen <name>` | Generate a model scaffold file named `<name>_app.py` | `gen user` |
| `debug <file> [args]` | Start the step-through debugger | `debug script.py` |
| `deploy [env]` | Simulate lint, test, build, and deploy stages | `everything deploy prod` |
| `pack <action> [name]` | Simulated package manager: `install`, `list`, `search`, `remove` | `pack install flask` |
| `quit` / `exit` | Leave the interactive shell | `quit` |

Debugger commands: `n` (next line), `p <expr>` (print expression), `b <line>` (breakpoint), `c` (continue), `q` (quit).

### Web API

With `everything serve 8080`:

```bash
# Health
curl http://localhost:8080/api/health

# Save a key/value row
curl -X POST http://localhost:8080/api/data \
  -H 'Content-Type: application/json' \
  -d '{"key": "test", "value": "hello"}'

# Read-only SQL
curl -X POST http://localhost:8080/api/sql \
  -H 'Content-Type: application/json' \
  -d '{"sql": "SELECT * FROM everything"}'

# Read a whitelisted table
curl http://localhost:8080/api/table/everything
```

The dashboard is at `http://localhost:8080/` and exposes a database explorer, SQL console, and basic request/uptime monitor.

### Python API

```python
from everything import DB, Model, Formatter, CI, PackageManager

db = DB()  # default: in-memory SQLite
db.q("CREATE TABLE test (id INTEGER PRIMARY KEY, name TEXT)")
db.q("INSERT INTO test VALUES (1, 'hello')")
print(db.fetch("SELECT * FROM test"))

class User(Model):
    _table = "users"
    id: int
    name: str

User.create_table(db)
User(id=1, name="alice").save(db)

formatted = Formatter.format("def foo():\nprint('hi')\n")
CI.simulate("prod")
PackageManager.handle("install", "flask")
```

## Behavior notes

- Running the CLI creates `data/everything.db` in the current directory with a WAL journal; `DB()` used from Python defaults to `:memory:`.
- The HTTP server binds to all interfaces on the chosen port, so do not expose it to an untrusted network.
- `/api/sql` rejects comments and mutating keywords such as `INSERT`, `UPDATE`, `DELETE`, and `DROP`; `/api/table/...` only allows the `everything` table.
- Requests are rate limited per client IP: more than 60 requests in a 60-second window return HTTP 429. CORS currently allows all origins.
- The debugger compiles and executes the target file and evaluates expressions with `eval()`. Only debug code you trust.
- `format` adjusts indentation only; it is not a full PEP 8 formatter. The CI and package-manager commands print simulated output and do not install packages or deploy anything.

## Troubleshooting

<details>
<summary><strong><code>everything</code> is not recognized</strong></summary>

Install the project in a virtual environment with `python -m pip install -e .`, or run `python everything.py` from the repository root. The console script is defined by `[project.scripts]` in `pyproject.toml`.

</details>

<details>
<summary><strong>Port 8080 is already in use</strong></summary>

Choose another port: `everything serve 8081`. The port is the second argument to `serve`.

</details>

<details>
<summary><strong>API returns 403 or 429</strong></summary>

`403` means the SQL contained a blocked keyword or the table was not `everything`. `429` means the per-IP rate window was exceeded; wait a minute or restart the server to clear the in-memory counters.

</details>

<details>
<summary><strong>Generated file is not importable</strong></summary>

`gen <name>` writes `<name>_app.py` into the current directory and expects `everything` to be importable from that environment. Install the package first or run from the repository root.

</details>

## Development

```bash
git clone https://github.com/SaadEddine-ware/One-file-everything.git
cd One-file-everything
python -m pip install -e .
python -m pytest tests -q
```

The built-in suite is also available with `everything test`. Ruff settings are declared in `pyproject.toml`; there is no CI workflow in this repository.

## License

GPL-3.0-or-later. See [LICENSE](LICENSE).
