"""Application-service layer for Clarity data-export use cases.

Sits between the MCP tool (transport) and the ``Api`` client (adapter),
providing a thin, dependency-injected seam that keeps tool-registration code
free of business logic.

Implements ``CONCEPT:CY-OS.governance.data-export-live-insights`` (Data Export / Live Insights) at the
application-service boundary.
"""

from typing import Any, Protocol

import requests
from scion_sdk.config import setting

_CLICK_METRICS = {
    "rageclickcount": "rageClickCount",
    "deadclickcount": "deadClickCount",
}


def _count(value: Any) -> int:
    try:
        return int(float(value))
    except (TypeError, ValueError):
        return 0


def click_metrics_by_url(payload: Any) -> list[dict[str, Any]]:
    """Reshape a URL-dimension export into one rage/dead-click row per URL.

    Clarity returns ``[{"metricName": ..., "information": [{"Url": ...}]}]``.
    A URL missing one of the two metrics reports ``0`` for it.
    """
    rows: dict[str, dict[str, Any]] = {}
    for metric in payload if isinstance(payload, list) else []:
        field = _CLICK_METRICS.get(str(metric.get("metricName", "")).lower())
        if field is None:
            continue
        for entry in metric.get("information") or []:
            url = entry.get("Url") or entry.get("url")
            if not url:
                continue
            row = rows.setdefault(
                url, {"url": url, "rageClickCount": 0, "deadClickCount": 0}
            )
            row[field] = _count(entry.get("subTotal"))
    return list(rows.values())


def with_click_metrics(serialized: Any, dimensions: list[Any]) -> Any:
    """Add ``click_metrics_by_url`` to a serialized export that has the URL dimension."""
    if not isinstance(serialized, dict) or not any(
        str(d).lower() == "url" for d in dimensions
    ):
        return serialized
    return {
        **serialized,
        "click_metrics_by_url": click_metrics_by_url(serialized.get("data")),
    }


def with_service(serialized: Any, service: str | None) -> Any:
    """Name the service each metric of a serialized export observes.

    The export carries no service name, so the connector's configured service is
    set as ``service`` on every metric. The link contract normalizes it. With no
    service configured the export is returned unchanged.
    """
    metrics = serialized.get("data") if isinstance(serialized, dict) else None
    if not service or not isinstance(metrics, list):
        return serialized
    return {
        **serialized,
        "data": [
            {**metric, "service": service} if isinstance(metric, dict) else metric
            for metric in metrics
        ],
    }


class DataExportClient(Protocol):
    """Structural type for the only client capability this service needs.

    Captures the actual dependency contract — a client exposing
    ``get_data_export`` — so both the concrete
    :class:`~clarity_api.api_client.Api` and lightweight test doubles satisfy
    it without an inheritance coupling.
    """

    def get_data_export(self, **kwargs: Any) -> requests.Response: ...


class InsightsService:
    """Use-case service for Clarity insights, built around an injected client.

    Args:
        client: Any client exposing ``get_data_export`` — typically a
            configured :class:`~clarity_api.api_client.Api` instance resolved
            via ``Depends(get_client)``.
        serializer: Callable that converts a ``requests.Response`` into an
            MCP-serializable structure. Injected for testability.
    """

    def __init__(self, client: DataExportClient, serializer: Any) -> None:
        self._client = client
        self._serialize = serializer

    async def get_data_export(self, **kwargs: Any) -> Any:
        """Execute a Clarity data export and return a serialized payload.

        CONCEPT:CY-OS.governance.data-export-live-insights — Data Export / Live Insights. Strips ``None`` values
        from ``kwargs`` and delegates to the injected client, then serializes. As a
        authoritative side effect it natively ingests the export into the medulla
        knowledge graph (typed :ClaritySession/:BehaviorInsight nodes + a :Document
        summary); ingestion failures propagate.
        """
        clean = {k: v for k, v in kwargs.items() if v is not None}
        response = self._client.get_data_export(**clean)
        await self._ingest(response, clean)
        return with_service(
            with_click_metrics(
                self._serialize(response),
                [clean.get(f"dimension_{n}") for n in (1, 2, 3)],
            ),
            setting("CLARITY_SERVICE", None),
        )

    @staticmethod
    async def _ingest(response: Any, params: dict[str, Any]) -> None:
        """Authoritatively ingest an export response into the knowledge graph."""
        from clarity_api.kg_ingest import ingest_response

        await ingest_response(response, params)


__all__ = [
    "InsightsService",
    "click_metrics_by_url",
    "with_click_metrics",
    "with_service",
]
