# One-File Everything

**A single Python file containing: web server, database, ORM, CLI, formatter, debugger, and CI simulator — zero dependencies.**

## What It Does

This is a single 644-line Python file that contains an entire development toolkit:
- **SQLite database** with WAL mode
- **ORM layer** with annotation-based models
- **HTTP web server** with REST API and frontend
- **Interactive CLI** with command shell
- **Python code formatter** (indentation fixer)
- **Step-through debugger** with breakpoints
- **CI/CD pipeline simulator** (lint → test → build → deploy)
- **Simulated package manager**

All with zero external dependencies — only Python stdlib.

## Why Use It?

- **Demonstration** — shows what's possible with a single file
- **Learning** — understand how databases, web servers, and ORMs work
- **Quick prototyping** — spin up a web server with database in seconds
- **Zero setup** — no pip install, no virtualenv, just run the file
- **Fun** — it's cool that everything fits in one file

## How It Works

The file is organized into 12 sections:

1. **Database** — SQLite wrapper with WAL mode
2. **ORM** — Annotation-based model layer
3. **Testing Framework** — Custom test runner
4. **CLI** — Interactive command shell
5. **Web Server** — Threading HTTP server
6. **Frontend** — Single-page HTML dashboard
7. **Code Formatter** — Python indentation fixer
8. **Debugger** — Step-through debugger with breakpoints
9. **CI/CD Simulator** — Pipeline simulation
10. **Package Manager** — Simulated packages
11. **Tests** — Built-in test suite
12. **Models** — DataPoint model

## Installation

```bash
pip install one-file-everything
```

Or run directly:
```bash
python3 everything.py
```

## Quick Start

```bash
# Start interactive CLI
everything

# Start web server on port 8080
everything serve

# Run built-in tests
everything test

# Format a Python file
everything format myfile.py

# Simulate CI pipeline
everything deploy prod
```

## CLI Commands

| Command | Description | Example |
|---------|-------------|---------|
| `serve [port]` | Start web server | `serve 8080` |
| `query <sql>` | Run SQL query | `SELECT * FROM everything` |
| `test` | Run built-in tests | `test` |
| `format <file>` | Format Python file | `format main.py` |
| `gen <name>` | Generate API scaffold | `gen user` |
| `debug <file>` | Step-through debugger | `debug script.py` |
| `deploy [env]` | Simulate CI/CD | `deploy prod` |
| `pack install\|list\|search` | Package manager | `pack install flask` |
| `quit` | Exit | `quit` |

## Web API

When you run `everything serve`, you get a web server with:

### Health Check
```bash
curl http://localhost:8080/api/health
```

### Save Data
```bash
curl -X POST http://localhost:8080/api/data \
  -H 'Content-Type: application/json' \
  -d '{"key": "test", "value": "hello"}'
```

### Run SQL (read-only)
```bash
curl -X POST http://localhost:8080/api/sql \
  -H 'Content-Type: application/json' \
  -d '{"sql": "SELECT * FROM everything"}'
```

The web frontend provides a dashboard with:
- Database explorer
- SQL console
- System monitor (uptime, requests, memory)

## Python API

```python
from everything import DB, Model, Formatter, CI, PackageManager

# Database
db = DB()  # In-memory
db.q("CREATE TABLE test (id INTEGER PRIMARY KEY, name TEXT)")
db.q("INSERT INTO test VALUES (1, 'hello')")
print(db.fetch("SELECT * FROM test"))

# ORM
class User(Model):
    _table = 'users'
    id: int
    name: str

User.create_table(db)
User(id=1, name='alice').save(db)
users = User.all(db)

# Formatter
formatted = Formatter.format("def foo():\nprint('hi')\n")

# CI Simulator
CI.simulate('prod')

# Package Manager
PackageManager.handle('install', 'flask')
```

## Security Notes

- The SQL endpoint is **read-only** (SELECT only)
- Table access is whitelisted (`everything` table only)
- Rate limiting is enabled (60 requests/minute per IP)
- The debugger uses `exec()`/`eval()` — only run trusted code

## Architecture

The entire project is a single file: `everything.py` (644 lines). It's installable as a package via `pyproject.toml`.

## License

GPLv3
