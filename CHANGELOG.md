# Changelog

## 1.0.0 — 2026-12-06

- Initial public release.
- `ov-mcp-client.py`: stdlib-only MCP client for a local OpenViking server (`list-tools`, `call-tool`).
- Nine tools allowlisted: health, search, find, remember, read, write, edit, list, tree.
- API key read from `~/.openviking/ovcli.conf` at runtime, never printed or logged.
- Endpoint fixed to `http://127.0.0.1:1933`; redirects rejected; no automatic retries.
- Tests in `tests/`, worked example in `examples/`.
