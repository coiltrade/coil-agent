# Connecting the Coil MCP server, per client

**Claude Code** (one command):

```bash
claude mcp add --transport http coil https://coil.trade/mcp
```

**Claude Code** (project `.mcp.json`):

```json
{
  "mcpServers": {
    "coil": { "type": "http", "url": "https://coil.trade/mcp" }
  }
}
```

**Claude Desktop** (`claude_desktop_config.json`) — Desktop's config file launches local
processes, so a remote HTTP server goes through the `mcp-remote` bridge:

```json
{
  "mcpServers": {
    "coil": {
      "command": "npx",
      "args": ["-y", "mcp-remote", "https://coil.trade/mcp"]
    }
  }
}
```

**Cursor** (`.cursor/mcp.json`):

```json
{
  "mcpServers": {
    "coil": { "url": "https://coil.trade/mcp" }
  }
}
```

The free sample needs no key. A Coil Live license ($49/mo) opens the live tools: add
`"headers": {"X-License-Key": "…"}` where your client supports it. A Coil Scanner license
($19/mo) does not open MCP; it works on the licensed REST tier (see the README).
