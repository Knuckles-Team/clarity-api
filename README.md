# Clarity

[Pages](https://knuckles-team.github.io/clarity-api/) | [Canopy](https://knuckles-team.github.io/architecture/#repo=clarity-api) | [Organization](https://knuckles-team.github.io/)

[![PyPI](https://img.shields.io/pypi/v/clarity-api)](https://pypi.org/project/clarity-api/) [![License](https://img.shields.io/pypi/l/clarity-api)](LICENSE) [![CI](https://github.com/Knuckles-Team/clarity-api/actions/workflows/connector.yml/badge.svg)](https://github.com/Knuckles-Team/clarity-api/actions/workflows/connector.yml)

See where visitors rage-click or hit dead clicks on your website, and pull Microsoft Clarity analytics exports.

## What you can ask

- Which pages on my site get the most rage clicks?
- Show me the Clarity dashboard data for my project over the last three days.
- Which URLs have dead clicks that I should fix first?

## Use it through Arbora

```bash
arbora plugin install --harness <harness>
```

`<harness>` is one of `claude-code`, `opencode`, `codex`, `grok`. Then ask your harness to find the tools: `find(intent="Clarity tools")`. Arbora serves this connector as the fleet server `clarity-api`.

If `find` does not list the tools, the connector is not enabled in your Arbora yet. Ask the operator of your Arbora to enable `clarity-api`, or start it yourself as below.

Without Arbora, install the package and start the server yourself:

```bash
pip install clarity-api
CLARITY_TOKEN=your-clarity-api-token clarity-api --transport stdio
```

## Example

Returns rage-click and dead-click counts for each URL; nothing in Clarity changes.

```python
act(
    op="fleet.call",
    params={
        "server": "clarity-api",
        "tool": "clarity_get_url_click_metrics",
        "arguments": {},
    },
)
```

## Tools by purpose

3 tools; 2 only read and change nothing. The last column names every tool that changes or removes data.

| Purpose | What you can do | Tools that change or remove data |
|---|---|---|
| Click metrics | Read rage-click and dead-click counts for each URL. | none |
| Data export | Retrieve the dashboard data insights of a Clarity project. | none |
| Knowledge graph | Load a Clarity data export into the knowledge graph. | `clarity_ingest_insights` |

## Settings

| Setting | Required | What it does |
|---|---|---|
| `CLARITY_TOKEN` | yes | The API token of your Clarity project. |
| `CLARITY_URL` | no | Base URL of the Clarity API, only needed to override the default. |

Transport, port, TLS profile and telemetry settings that every connector shares come from the SDK (`SCION_*` and `MCP_*`; see the scion-sdk documentation). Secrets are never written to logs.

## Development

```bash
scripts/bootstrap.sh
uv run pytest
```

Architecture and the full environment-variable reference are in [`docs/`](docs/).

## License

MIT. See [LICENSE](LICENSE).
