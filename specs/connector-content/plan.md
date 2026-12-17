# CONN-CLARITY-API-CONNECTOR-CONTENT — Implementation plan

Governing spec: [spec.md](spec.md). Rows: [requirements.md](requirements.md).

## Summary

`pyproject.toml` declares `clarity-mcp` as the connector identity. `create_mcp_server` resolves the packaged content of `clarity_api` from it.

## Technical Context

- **Language/Version**: Python 3.14 (floor 3.12)
- **Primary Dependencies**: scion-sdk, fastmcp
- **Storage**: N/A; the connector stores nothing
- **Testing**: pytest; the proof level each row names
- **Target Platform**: Linux containers
- **Project Type**: connector (MCP server)
- **Performance Goals**: N/A
- **Constraints**: one tool per API operation; shared capabilities come from the SDK
- **Scale/Scope**: 2 rows

## Constitution Check

- One owner per concept: pass. The connector owns one external system's calls, mappings and tools only.
- Connectors depend on the SDK and are called through arbora: pass.
- No ratchets: pass. The rows add no suppression.

## Project Structure

```text
pyproject.toml  existing
```

## Phase 0: Research

No unknowns. Each row names the code it touches.

## Phase 1: Design

The rows are delivered in place; the design is the caller chain below.

## Phase 2: Task approach

`tasks.md` holds one task line per row, producer first.

## Complexity Tracking

None. The constitution check passed.

## Build contract

The repository pre-commit hooks apply: `ruff-format`, `connector-standard`, `secrets`, `tests-fast`. Each row names its proving test. No suppression and no duplicate implementation.

## Production caller chain

1. `CONN-CLARITY-API-CONNECTOR-CONTENT-R001`: the scion_sdk.connector entry point clarity-mcp in pyproject.toml resolves to clarity_api/__init__.py::connector (line 86), which the clarity-mcp console script (scion_sdk.cli:serve) serves; packaged content lives in clarity_api/skills, clarity_api/ontology and clarity_api/prompts (scion_sdk.prompt_providers entry point).
2. `CONN-CLARITY-API-CONNECTOR-CONTENT-R005`: MCP `prompts/list` -> `clarity_api/prompts/clarity-behavior-analyst.json` served by the SDK from the package.
3. `CONN-CLARITY-API-CONNECTOR-CONTENT-R006`: MCP `prompts/list` -> `clarity_api/prompts/clarity-data-steward.json` served by the SDK from the package.
4. `CONN-CLARITY-API-CONNECTOR-CONTENT-R007`: MCP `prompts/list` -> `clarity_api/prompts/clarity-operator.json` served by the SDK from the package.

## Cross-repo seams

none. The cited owner rows are library capabilities the connector calls in process; spec.md names them.
