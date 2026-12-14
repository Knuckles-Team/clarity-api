"""CONN-CLARITY-API-CONNECTOR-CONTENT-R004: the export links to the service it observes."""

from __future__ import annotations

import pytest
from scion_sdk.ingest.live_declaration import load_declaration
from scion_sdk.links import declaration_problem, get_contract, normalize_key

from clarity_api.services.insights_service import with_service
from tests.link_support import emit, key_nodes, link_edges, served_declaration

PACKAGE = "clarity_api"
SOURCE = "clarity-insights"
CONTRACT = "service-slo-link"


def _metric(name: str, service: object) -> dict[str, object]:
    return {
        "metricName": name,
        "information": [{"totalSessionCount": "100"}],
        "service": service,
    }


def _edge():
    spec = load_declaration(PACKAGE).source(SOURCE)
    assert spec is not None
    (edge,) = spec.edges
    return spec, edge


# spec: CONN-CLARITY-API-CONNECTOR-CONTENT-R004
@pytest.mark.spec("CONN-CLARITY-API-CONNECTOR-CONTENT-R004")
def test_the_source_declares_a_reference_edge_of_the_contract() -> None:
    spec, edge = _edge()
    assert (edge.contract, edge.role) == (CONTRACT, "reference")
    assert edge.relationship == get_contract(CONTRACT).reference_relationship
    assert edge.target_field == "service"
    assert declaration_problem(CONTRACT, "reference", spec.record_type) is None


# spec: CONN-CLARITY-API-CONNECTOR-CONTENT-R004
@pytest.mark.spec("CONN-CLARITY-API-CONNECTOR-CONTENT-R004")
@pytest.mark.parametrize(
    "raw",
    ["Billing Service", "billing-service", " BILLING_SERVICE ", "billing.service"],
)
def test_the_emitted_key_is_the_contracts_own_key(raw: str) -> None:
    report, changes = emit(PACKAGE, SOURCE, [_metric("Traffic", raw)])
    key = normalize_key(get_contract(CONTRACT), raw)
    assert key == "service:billing-service"
    node_id = f"linkkey:{CONTRACT}:{key}"
    assert report.state == "completed"
    assert key_nodes(changes) == {node_id: {"contract": CONTRACT, "key": key}}
    assert link_edges(changes) == {("Traffic", "observesService", node_id)}


# spec: CONN-CLARITY-API-CONNECTOR-CONTENT-R004
@pytest.mark.spec("CONN-CLARITY-API-CONNECTOR-CONTENT-R004")
def test_an_unusable_key_refuses_one_edge_and_not_the_run() -> None:
    report, changes = emit(
        PACKAGE,
        SOURCE,
        [_metric("Traffic", "!!!"), _metric("EngagementTime", "Billing Service")],
    )
    assert report.state == "completed"
    assert report.link_refusals == 1
    (sample,) = report.link_refusal_samples
    assert (sample.record_id, sample.code) == ("Traffic", "LINK_KEY_INVALID")
    assert {source for source, _, _ in link_edges(changes)} == {"EngagementTime"}


# spec: CONN-CLARITY-API-CONNECTOR-CONTENT-R004
@pytest.mark.spec("CONN-CLARITY-API-CONNECTOR-CONTENT-R004")
def test_the_export_names_the_configured_service() -> None:
    serialized = {"status_code": 200, "data": [{"metricName": "Traffic"}]}
    stamped = with_service(serialized, "billing-service")
    assert stamped["data"] == [{"metricName": "Traffic", "service": "billing-service"}]
    assert with_service(serialized, None) == serialized
    assert with_service({"status_code": 500, "data": None}, "billing-service") == {
        "status_code": 500,
        "data": None,
    }


# spec: CONN-CLARITY-API-CONNECTOR-CONTENT-R004
@pytest.mark.spec("CONN-CLARITY-API-CONNECTOR-CONTENT-R004")
def test_the_served_resources_declare_the_edge() -> None:
    """The declaration read back from connector://resources keeps the edge."""
    spec = served_declaration(PACKAGE).source(SOURCE)
    assert spec is not None
    (edge,) = spec.edges
    assert (edge.contract, edge.role, edge.relationship) == (
        CONTRACT,
        "reference",
        "observesService",
    )
