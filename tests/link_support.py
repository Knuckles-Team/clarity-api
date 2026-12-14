"""Run one declared source through the real sync runner over recorded records.

The helper of the link-emission tests: it loads the connector's own declaration,
serves recorded records as the source tool's result and returns what the runner
submitted, so a test reads the emitted key nodes and relationships.
"""

from __future__ import annotations

import asyncio
from collections.abc import Mapping
from types import SimpleNamespace
from typing import Any

from scion_sdk.ingest import ContractSource
from scion_sdk.ingest.live_declaration import load_declaration
from scion_sdk.ingest.source_sync import (
    SourceCheckpointState,
    SourceSyncReport,
    SourceSyncRunner,
)

_CONTRACT = ContractSource(digest="a" * 64)


class _Session:
    def __init__(self, result: Any) -> None:
        self._result = result

    async def tool_is_read_only(self, name: str) -> bool:
        return True

    async def call_tool(self, name: str, arguments: Mapping[str, Any]) -> Any:
        return self._result


class _Ingest:
    def __init__(self) -> None:
        self.changes: list[Any] = []

    async def submit(self, binding: Any, changes: Any) -> Any:
        self.changes.append(changes)
        return SimpleNamespace(batch_digest=f"digest-{len(self.changes)}")


class _Checkpoints:
    def __init__(self) -> None:
        self._stored: dict[tuple[str, str], tuple[SourceCheckpointState, int]] = {}

    async def load(self, connector: str, source_id: str) -> Any:
        return self._stored.get(
            (connector, source_id),
            (SourceCheckpointState(connector=connector, source_id=source_id), 0),
        )

    async def store(self, state: SourceCheckpointState, version: int) -> int:
        self._stored[(state.connector, state.source_id)] = (state, version + 1)
        return version + 1


def nest(path: str, records: list[dict[str, Any]]) -> Any:
    """The tool result that holds ``records`` at the dotted ``path``."""
    result: Any = records
    for part in reversed([p for p in path.split(".") if p]):
        result = {part: result}
    return result


async def _emit(
    package: str, source_id: str, records: list[dict[str, Any]]
) -> tuple[SourceSyncReport, list[Any]]:
    """Sync ``records`` through the declared source ``source_id`` (the async form)."""
    declaration = load_declaration(package)
    spec = declaration.source(source_id)
    assert spec is not None, f"{package} declares no source {source_id}"
    ingest = _Ingest()

    async def no_sleep(_seconds: float) -> None:
        return None

    runner = SourceSyncRunner(
        connector=declaration.connector,
        server=declaration.connector,
        session=_Session(nest(spec.records_path, records)),
        ingest=ingest,
        checkpoints=_Checkpoints(),
        contract=_CONTRACT,
        sleep=no_sleep,
    )
    report = await runner.sync(spec, mode="full")
    return report, ingest.changes


def emit(
    package: str, source_id: str, records: list[dict[str, Any]]
) -> tuple[SourceSyncReport, list[Any]]:
    """Sync ``records`` through the declared source; the run report and the change sets."""
    return asyncio.run(_emit(package, source_id, records))


def link_edges(changes: list[Any]) -> set[tuple[str, str, str]]:
    """Every ``(record id, relationship, key node id)`` of the link-key edges."""
    return {
        (str(rel.source.id), rel.relationship, str(rel.target))
        for batch in changes
        for rel in batch.relationships
        if str(rel.target).startswith("linkkey:")
    }


def key_nodes(changes: list[Any]) -> dict[str, dict[str, Any]]:
    """The key nodes by id, each with its ``contract`` and ``key`` payload."""
    return {
        entity.id: dict(entity.properties)
        for batch in changes
        for entity in batch.entities
        if entity.node_type == "LinkKey"
    }


def served_declaration(package: str) -> Any:
    """The declaration read back from the served ``connector://resources`` resource."""
    import json

    from fastmcp import Client
    from scion_sdk.connector import build_server
    from scion_sdk.manifest.sources import IngestSourceDeclaration

    async def read() -> Any:
        server = build_server(package, command_args=[])[1]
        async with Client(server) as client:
            contents = await client.read_resource("connector://resources")
        return json.loads(contents[0].text)

    return IngestSourceDeclaration.model_validate(asyncio.run(read()))
