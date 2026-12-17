# CONN-CLARITY-API-CONNECTOR-CONTENT — Test specification

Governing spec: [spec.md](spec.md).

| Test ID | Requirement | Proving test | Expected observation |
|---|---|---|---|
| T-001 | `CONN-CLARITY-API-CONNECTOR-CONTENT-R001` | `tests/test_default_content_surfaces.py`, `tests/test_ontology_one_schema.py` | The listings include the packaged skills, ontology and prompts. |
| T-002 | `CONN-CLARITY-API-CONNECTOR-CONTENT-R005` | `tests/test_agent_rows.py` | The prompt `clarity-behavior-analyst` has exactly one row and the row names only tools the prompt holds. |
| T-003 | `CONN-CLARITY-API-CONNECTOR-CONTENT-R006` | `tests/test_agent_rows.py` | The prompt `clarity-data-steward` has exactly one row and the row names only tools the prompt holds. |
| T-004 | `CONN-CLARITY-API-CONNECTOR-CONTENT-R007` | `tests/test_agent_rows.py` | The prompt `clarity-operator` has exactly one row and the row names only tools the prompt holds. |
| T-005 | `CONN-CLARITY-API-CONNECTOR-CONTENT-R008` | `tests/test_connector_declaration.py::test_the_declaration_names_only_what_the_connector_serves` | Test: every named tool and parameter is served. |

## Rows awaiting bound tests
- `CONN-CLARITY-API-CONNECTOR-CONTENT-R002`: planned proof `tests/test_access_contracts.py::test_competency_contracts_certified`. Expected: Certification passes and the page_metric recording validates against its contract columns and key url_date.. Refusal: A contract naming a missing tool or a recording missing a declared column fails certification..

## Row test entries

- `CONN-CLARITY-API-CONNECTOR-CONTENT-R003`: `tests/test_scion_sdk_served.py::test_the_installed_scion_sdk_satisfies_every_declared_requirement` — reads every scion-sdk requirement from pyproject.toml, asserts the installed scion-sdk satisfies each, and drives the SDK RefusalError the served refusals ride on.
- `CONN-CLARITY-API-CONNECTOR-CONTENT-R004`: `tests/test_service_link_edge.py::test_the_emitted_key_is_the_contracts_own_key` — serves recorded metrics through the real sync runner and asserts the key node and the observesService edge match the contract key for each spelling; `test_an_unusable_key_refuses_one_edge_and_not_the_run` asserts one per-edge refusal with a completed run.
- `CONN-CLARITY-API-CONNECTOR-CONTENT-R008`: `tests/test_tool_effects.py::test_every_served_tool_states_read_only_destructive_or_an_effect` — builds the real server and asserts every tool states its effect.

## Failure modes

| Row | Invalid input | Missing dependency | Concurrency or race | Partial failure | Retry and idempotency | Timeout or limit | Authz boundary | Upgrade, migration, rollback |
|---|---|---|---|---|---|---|---|---|
| `CONN-CLARITY-API-CONNECTOR-CONTENT-R003` | n/a: the row reads a manifest and the installed distribution, it takes no input | n/a: the dependency set is fixed by pyproject.toml | n/a: resolution is single-threaded at build time | n/a: an unsatisfied requirement fails the bound test whole | n/a: reading them is a pure read | n/a: no I/O beyond the local files | n/a: the row holds no credential | `CONN-CLARITY-API-CONNECTOR-CONTENT-R003` (the bound test fails when the installed scion-sdk leaves a declared range) |
| `CONN-CLARITY-API-CONNECTOR-CONTENT-R004` | `CONN-CLARITY-API-CONNECTOR-CONTENT-R004` (a service name that is no key refuses one edge) | n/a: with no CLARITY_SERVICE setting the export carries no service and emits no edge | n/a: each metric is read and mapped on its own | `CONN-CLARITY-API-CONNECTOR-CONTENT-R004` (a refused edge leaves the record and its other edges in the batch) | n/a: the key node id is a pure function of the contract and the key, so a replay lands the same node | n/a: the sync budget of the SDK bounds the run | n/a: the row reads one export with the existing credential | n/a: the edge is added in the same release as the SDK 0.17 move |
| `CONN-CLARITY-API-CONNECTOR-CONTENT-R005` | n/a: the declaration is authored code | n/a: it needs only the SDK | n/a: read once at start | n/a: built whole | n/a: deterministic | n/a: bounded | n/a: it gates certification only | n/a: older SDKs never import the module |
| `CONN-CLARITY-API-CONNECTOR-CONTENT-R009` | `CONN-CLARITY-API-CONNECTOR-CONTENT-R009` (a served tool that states no effect fails the proving test) | n/a: the row declares a static table; it holds no runtime state | n/a: the row declares a static table; it holds no runtime state | n/a: the declaration and the served tools are read together by the proving test | n/a: reading a declaration is repeatable | n/a: the row sets no limit | `CONN-CLARITY-API-CONNECTOR-CONTENT-R009` (the effect declaration is what the caller's approval rules read) | n/a: removing the row restores the prior declaration |
