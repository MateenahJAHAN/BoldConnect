# Synapse – Agent Instructions

## Cursor Cloud specific instructions

**Product**: Synapse is an MCP (Model Context Protocol) server for AI-assisted drug discovery, wrapping the BOLD-GPCRs model. It runs on stdio (no HTTP port) and uses a dummy engine by default for development.

### Running services

- **MCP server**: `python3 -m synapse_mcp.server` (stdio-based; no HTTP endpoint). The server exits when stdin closes.
- By default the dummy engine is used (deterministic hash-based scoring). No external model, database, or network service is required.

### Key commands

| Task | Command |
|---|---|
| Install deps | `pip install -r requirements.txt -r requirements-dev.txt` |
| Unit tests | `python3 -m pytest` |
| MCP smoke test | `python3 scripts/mcp_smoke_test.py` |
| Run server | `python3 -m synapse_mcp.server` |

See `README.md` for full configuration environment variables and adapter wiring.

### Gotchas

- The `mcp` package installs scripts to `~/.local/bin` which may not be on `PATH`; always invoke tools via `python3 -m` (e.g. `python3 -m pytest`).
- The smoke test (`scripts/mcp_smoke_test.py`) launches the server as a subprocess over stdio and exercises all three tools. It is the best single-command end-to-end validation.
- The Anthropic Haiku demo (`scripts/anthropic_haiku_test.py`) requires `ANTHROPIC_API_KEY` and is optional.
