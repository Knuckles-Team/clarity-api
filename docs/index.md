# Microsoft Clarity

Connects to Microsoft Clarity: request data exports, read click metrics for a page URL, and send insights back.

**Ask your agent**

- How many clicks did the pricing page get last week?
- Which pages had the most clicks this month?
- Is the data export ready to download yet?

**Use it through Arbora.** Connect your assistant once with `arbora plugin install --harness <your harness>`,
then ask in plain words, or look for its tools with `find(intent="Microsoft Clarity tools")`. [How to use Arbora](/use/).

**Install it on its own**

```
pip install clarity-api
```

**What needs your approval.** Anything that changes data asks first, for example `clarity_ingest_insights`.

## Overview

`clarity-api` wraps the [Microsoft Clarity Data Export API](https://learn.microsoft.com/en-us/clarity/setup-and-installation/clarity-data-export-api)
with typed, deterministic MCP tools and an optional Pydantic-AI agent server. It provides:

- **`Api`** — a Python client (`clarity_api.api_client.Api`) composed from per-domain
  mixins. It validates credentials against `GET /projects` and exposes
  `get_data_export` for live dashboard insights.
- **Typed MCP tools** — `clarity_get_data_export` and `clarity_ingest_insights`
  (`CONCEPT:CY-OS.governance.data-export-live-insights`).
- **An A2A agent server** — a Pydantic-AI graph agent (console script `clarity-agent`)
  that calls the MCP tool surface and exposes an AG-UI web interface.

The connector remains inactive when credentials are absent: configure `CLARITY_URL`
and `CLARITY_TOKEN` to connect it to the operator's Clarity project.

## Explore the documentation

<div class="grid cards" markdown>

- :material-rocket-start: **[Installation](installation.md)** — pip, source, extras, and the prebuilt Docker image.
- :material-server-network: **[Deployment](deployment.md)** — run the MCP and agent servers, Docker Compose.
- :material-console: **[Usage](usage.md)** — the MCP tools, the `Api` client, and the CLI.
- :material-sitemap: **[Overview](overview.md)** — the action-routed tool surface and architecture.
- :material-tag-multiple: **[Concepts](concepts.md)** — the `CONCEPT:CLA-*` registry.

</div>

## Quick start

```bash
pip install "clarity-api[mcp]"
clarity-mcp                        # stdio MCP server (default transport)
```

Connect it to a Clarity project:

```bash
export CLARITY_URL=https://www.clarity.ms
export CLARITY_TOKEN=<your-clarity-token>
clarity-mcp --transport streamable-http --host 0.0.0.0 --port 8000
```

See **[Installation](installation.md)** and **[Deployment](deployment.md)** for the
full matrix (PyPI extras, Docker image, all transports, the agent server).
