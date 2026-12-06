# openviking-mcp-client

A minimal, dependency-free Python client for a local OpenViking memory server. It lets scripts and agents call OpenViking tools from the command line over the MCP (Model Context Protocol) Streamable HTTP transport. Standard library only, no packages to install.

I built this to give several AI agents one shared memory: the client runs where the OpenViking server lives and reads the API key from that machine's own config, so the key never travels over the network. It is in daily use as the memory layer of a small multi-agent video-production team.

## Requirements

- Python 3.9+
- A running OpenViking server on the same machine (default endpoint `http://127.0.0.1:1933/mcp`)
- A User/Admin API key in `~/.openviking/ovcli.conf` (JSON, `{"api_key": "..."}`)

## Usage

```bash
# List the tools the server exposes
python3 ov-mcp-client.py list-tools

# Check the server is healthy
echo '{}' | python3 ov-mcp-client.py call-tool --name health --arguments-file -

# Search stored memories
echo '{"query": "shared workspace"}' | python3 ov-mcp-client.py call-tool --name find --arguments-file -

# Save a memory
echo '{"messages": [{"role": "user", "content": "The team shares one workspace folder."}]}' | python3 ov-mcp-client.py call-tool --name remember --arguments-file -
```

Arguments can also come from a file: `--arguments-file args.json`.

A worked end-to-end example (saves a note, then finds it again) is in `examples/save_and_find.py`:

```bash
python3 examples/save_and_find.py
```

## Project layout

```
openviking-mcp-client/
├── ov-mcp-client.py            # the client (stdlib only)
├── examples/
│   └── save_and_find.py        # remember + find round trip
├── tests/
│   └── test_ov_mcp_client.py   # unit tests, no server needed
├── README.md
├── CHANGELOG.md
└── LICENSE
```

## Tests

```bash
python3 -m unittest discover -s tests -v
```

The tests cover JSON-RPC decoding, endpoint validation, API-key loading, and the tool allowlist. They need no running server and make no network calls.

## Tools

Only nine tools are callable, by design: `health`, `search`, `find`, `remember`, `read`, `write`, `edit`, `list`, `tree`. Any other tool name is refused before any network call, so a typo or a wrong instruction cannot reach the server.

## Security

- The API key is read from your own config file at runtime and sent only as an `Authorization: Bearer` header to localhost. It is never printed, logged, or passed on the command line.
- The endpoint is fixed to `http://127.0.0.1:1933` and HTTP redirects are rejected.
- Failed calls are never retried automatically. If a write fails, check its result before running it again.

## License

MIT. See [LICENSE](LICENSE).
