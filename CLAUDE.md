# testit-mcp

Read-only MCP server for Test IT TMS.

## Structure

```
testit_mcp/
├── __main__.py   — entry point, runs FastMCP via stdio
├── server.py     — MCP tool definitions + instructions for Claude
├── client.py     — HTTP client for Test IT API v2 (httpx, timeout 30s)
└── config.py     — loads TESTIT_URL and TESTIT_PRIVATE_TOKEN from env
```

## Stack

- **FastMCP** — MCP server framework (@mcp.tool() decorator registers functions as tools)
- **httpx** — HTTP client with timeouts
- **Test IT API v2** — REST API, auth via PrivateToken header

## Adding a new tool

1. Add a method to `client.py` (HTTP request to the API)
2. Add a function with `@mcp.tool()` to `server.py` with `annotations={"readOnlyHint": True}`
3. Wrap the call in `_api_call()` to convert API errors into ToolError
4. Restart Claude Code

## Principles

- Read-only only: no POST/PUT/DELETE that modify data
- All tools must have `readOnlyHint: True` annotation
- Tool descriptions in English
- Parameters via `Annotated[type, Field(description=...)]`
