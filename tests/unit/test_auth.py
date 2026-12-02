"""Tests for the ``auth.get_client`` dependency factory.

Covers ``CONCEPT:CY-OS.identity.credential-auth-factory-supports`` (Credential & Auth Factory).
"""

import importlib.util

import pytest

from .fixtures import TEST_TOKEN

# get_client uses scion_sdk.auth.delegation for OIDC token exchange.
try:
    _HAS_DELEGATED_AUTH = (
        importlib.util.find_spec("scion_sdk.auth.delegation") is not None
    )
except ModuleNotFoundError:
    _HAS_DELEGATED_AUTH = False
pytestmark = pytest.mark.skipif(
    not _HAS_DELEGATED_AUTH,
    reason="scion-sdk (scion_sdk.auth.delegation) not installed",
)


@pytest.fixture
def configured_env(monkeypatch):
    """Set the standard Clarity credentials in the environment."""
    monkeypatch.setenv("CLARITY_URL", "https://www.clarity.ms")
    monkeypatch.setenv("CLARITY_TOKEN", TEST_TOKEN)


@pytest.mark.concept("CY-OS.identity.credential-auth-factory-supports")
def test_concept_cla_002_get_client_returns_api(configured_env):
    """CLA-002: the fixed-credential path returns a validated ``Api`` instance."""
    from clarity_api.api_client import Api
    from clarity_api.auth import get_client

    client = get_client(instance="https://www.clarity.ms", token=TEST_TOKEN)
    assert isinstance(client, Api)
    assert client.url == "https://www.clarity.ms"
    assert client.headers is not None
    assert client.headers["Authorization"] == "Bearer mock_token"


@pytest.mark.concept("CY-OS.identity.credential-auth-factory-supports")
def test_concept_cla_002_get_client_data_export(configured_env):
    """CLA-002: a client built by the factory can perform a data export."""
    from clarity_api.auth import get_client

    client = get_client(instance="https://www.clarity.ms", token=TEST_TOKEN)
    response = client.get_data_export(number_of_days=1)
    assert response.status_code == 200
    assert "data" in response.json()
