# CONN-CLARITY-API-CONNECTOR-CONTENT — The connector serves its packaged content

Part: conn.business.clarity-api — clarity-api

Owner: clarity-api. Cross-repo IDs: `SCION-CONNECTOR-CONTROL-R071`, `SCION-CONNECTOR-CONTROL-R073`.

## Purpose and user stories

The `clarity-mcp` server serves its packaged skills, prompts and ontology to any client, with no wiring of its own.

## Why a new spec

The specs of this repository were read; none owns this capability. This spec states it for this connector only.

## Scope and interfaces

In scope: the rows of [requirements.md](requirements.md). Out of scope: the SDK modules and the engine, which own the shared capabilities.

## User Scenarios & Testing

### User Story 1 - The connector serves its packaged content (Priority: P1)

The `clarity-mcp` server serves its packaged skills, prompts and ontology to any client, with no wiring of its own.

**Acceptance Scenarios**:

1. **Given** the connector is configured, **When** the behaviour of row `CONN-CLARITY-API-CONNECTOR-CONTENT-R001` (default content) is exercised, **Then** `resources/list` includes `skill://` and `ontology://`; `prompts/list` includes each packaged prompt.
2. **Given** the connector is configured, **When** the behaviour of row `CONN-CLARITY-API-CONNECTOR-CONTENT-R002` (declare access contracts for the competency reads of clarity-api) is exercised, **Then** declare access contracts for the competency reads of clarity-api.

### Edge Cases

- If `CONN-CLARITY-API-CONNECTOR-CONTENT-R001` is not met, its proving test fails: default content.
- If `CONN-CLARITY-API-CONNECTOR-CONTENT-R002` is not met, its proving test fails: declare access contracts for the competency reads of clarity-api.

## Requirements

- **FR-001**: Default content. Rows: `CONN-CLARITY-API-CONNECTOR-CONTENT-R001`.
- **FR-002**: Declare access contracts for the competency reads of clarity-api. Rows: `CONN-CLARITY-API-CONNECTOR-CONTENT-R002`.
- **FR-003**: Behavior analyst agent. Rows: `CONN-CLARITY-API-CONNECTOR-CONTENT-R005`.
- **FR-004**: Analytics data steward agent: keep Clarity behavioral analytics current in the knowledge graph. Rows: `CONN-CLARITY-API-CONNECTOR-CONTENT-R006`.
- **FR-005**: Clarity operator agent. Rows: `CONN-CLARITY-API-CONNECTOR-CONTENT-R007`.

## Success Criteria

- **SC-001**: `resources/list` includes `skill://` and `ontology://`; `prompts/list` includes each packaged prompt. Rows: `CONN-CLARITY-API-CONNECTOR-CONTENT-R001`.
- **SC-002**: Declare access contracts for the competency reads of clarity-api. Rows: `CONN-CLARITY-API-CONNECTOR-CONTENT-R002`.
- **SC-003**: The prompt `clarity-behavior-analyst` is named by exactly one row that states its outcome, tools, changes, approvals and refusals. Rows: `CONN-CLARITY-API-CONNECTOR-CONTENT-R005`.
- **SC-004**: The prompt `clarity-data-steward` is named by exactly one row that states its outcome, tools, changes, approvals and refusals. Rows: `CONN-CLARITY-API-CONNECTOR-CONTENT-R006`.
- **SC-005**: The prompt `clarity-operator` is named by exactly one row that states its outcome, tools, changes, approvals and refusals. Rows: `CONN-CLARITY-API-CONNECTOR-CONTENT-R007`.

## Assumptions

- The external system is reachable with operator-supplied credentials.
- The SDK and engine contracts the rows cite are at the floors declared in `pyproject.toml`.

## Traceability

| Label | Rows | Design section | Test ID | Evidence |
|---|---|---|---|---|
| FR-001 | `CONN-CLARITY-API-CONNECTOR-CONTENT-R001` | [plan.md](plan.md) | T-001 | [test-spec.md](test-spec.md) |
| FR-002 | `CONN-CLARITY-API-CONNECTOR-CONTENT-R002` | [plan.md](plan.md) | T-002 | [test-spec.md](test-spec.md) |
| FR-003 | `CONN-CLARITY-API-CONNECTOR-CONTENT-R005` | [plan.md](plan.md) | T-002 | [test-spec.md](test-spec.md) |
| FR-004 | `CONN-CLARITY-API-CONNECTOR-CONTENT-R006` | [plan.md](plan.md) | T-003 | [test-spec.md](test-spec.md) |
| FR-005 | `CONN-CLARITY-API-CONNECTOR-CONTENT-R007` | [plan.md](plan.md) | T-004 | [test-spec.md](test-spec.md) |

## Cross-connector use cases

### CQ-1 Which services show friction and also have an alerting dashboard?

Joins BehaviorInsight from clarity-api with Dashboard from grafana-mcp and CmdbBusinessService from servicenow-api.

- Join keys: the shared service key `service:{name}` of the service-slo-link contract; the business service is the anchor and each observing record is a reference.
- OWL: `clarity:observesService` is a sub-property of `core:observesService` with domain `BehaviorInsight` and range `core:LinkKey`; the engine derives the join over `hasLinkKey`.
- SHACL: each BehaviorInsight has at most one observesService per service key; the key matches `service:[a-z0-9-]+`.
- UQL: match (i:BehaviorInsight)-[:observesService]->(k:LinkKey)<-[:hasLinkKey]-(s:CmdbBusinessService), (d:Dashboard)-[:observesService]->(k) return s.name, i.metricName, d.title

### CQ-2 Which business services have behavior data but no uptime monitor?

Joins BehaviorInsight from clarity-api with UptimeMonitor from uptime-kuma-agent and FactSheet from leanix-agent.

- Join keys: the shared service key `service:{name}`; the fact sheet name is the anchor.
- OWL: `core:observesService` is derived over the key for both observing classes; a service with no UptimeMonitor reference is the open case.
- SHACL: a key node has a contract and a key property, both strings, and at least one anchor.
- UQL: match (f:FactSheet)-[:hasLinkKey]->(k:LinkKey)<-[:observesService]-(i:BehaviorInsight) where not exists ((m:UptimeMonitor)-[:observesService]->(k)) return f.name

### CQ-3 Which traces and sessions describe the same service?

Joins ClaritySession from clarity-api with Trace from langfuse-agent and Deployment from container-manager-mcp.

- Join keys: the shared service key `service:{name}`; the deployment service name is the anchor.
- OWL: `core:observesService` links each observing record to the same key node as the deployment.
- SHACL: the session counts are non-negative integers; a metric with no service name emits no key edge.
- UQL: match (d:Deployment)-[:hasLinkKey]->(k:LinkKey)<-[:observesService]-(t:Trace), (k)<-[:observesService]-(i:BehaviorInsight) return d.name, count(t), sum(i.totalSessionCount)
