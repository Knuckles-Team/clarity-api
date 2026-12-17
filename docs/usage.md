# Usage

## Python `Api` client

```python
import clarity_api

client = clarity_api.Api(
    url="https://www.clarity.ms",
    token="<CLARITY_TOKEN>",
)

response = client.get_data_export(
    number_of_days=2,
    dimension_1="OS",
    dimension_2="Channel",
)
print(response.status_code)
print(response.json())
```

The original `from clarity_api.clarity_api import Api` import continues to work; it
re-exports the same facade.

### Parameters

| Parameter | Values | Description |
|-----------|--------|-------------|
| `number_of_days` / `numOfDays` | 1, 2, 3 | Last 24, 48, or 72 hours |
| `dimension_1` / `dimension1` | see below | First breakdown dimension |
| `dimension_2` / `dimension2` | see below | Second breakdown dimension |
| `dimension_3` / `dimension3` | see below | Third breakdown dimension |

**Dimension options**: `Browser`, `Device`, `Country`, `OS`, `Source`, `Medium`,
`Campaign`, `Channel`, `URL`.

## Authentication

`clarity_api.auth.get_client` builds the `Api` client the MCP tools use and picks
the credential in this order:

1. **OIDC delegation.** When delegation is enabled and the caller carries a
   verified token, the caller's token is exchanged for a Clarity access token
   (RFC 8693 token exchange). If the exchange fails, the call fails; it does not
   fall back to the fixed token.
2. **Fixed token.** Otherwise the `CLARITY_TOKEN` setting is used against
   `CLARITY_URL`.

Constructing the client validates the credentials against `GET /projects`.

## MCP server (`clarity-mcp`)

```bash
clarity-mcp                                       # stdio (default)
clarity-mcp --transport streamable-http --port 8000
clarity-mcp --transport sse --port 8000
```

### Available MCP tools

| Tool | Concept | Description |
|------|---------|-------------|
| `clarity_get_data_export` | `CONCEPT:CY-OS.governance.data-export-live-insights` | Export Clarity dashboard data / live insights |
| `clarity_ingest_insights` | `CONCEPT:CY-OS.governance.data-export-live-insights` | Ingest an export into the knowledge graph |

Tools take typed arguments (`number_of_days`, `dimension_1` to `dimension_3`):

```json
{
  "action": "get_data_export",
  "params_json": "{\"number_of_days\": 3, \"dimension_1\": \"OS\"}"
}
```

### Dynamic tool selection

Each tool domain is gated behind an env toggle so deployments can trim their
surface:

| Toggle | Default | Domain |
|--------|---------|--------|
| `INSIGHTSTOOL` | `True` | `clarity_ingest_insights` |

## Agent server (`clarity-agent`)

```bash
clarity-agent --web --provider openai --model-id gpt-4o
```

The agent auto-discovers the MCP tools via `mcp_config.json` and exposes an
AG-UI web interface.
