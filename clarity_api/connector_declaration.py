"""What Clarity provides to the core (SCION-CONNECTOR-CONTROL-R075.9).

Declared in typed code; the served ``connector://resources`` is derived from it.
"""

from __future__ import annotations

from scion_sdk.manifest.connector_declaration import (
    ConnectorDeclaration,
    DashboardCard,
)
from scion_sdk.manifest.connector_profile import (
    ConnectorProfile,
    ProfileExample,
    ProfilePurpose,
    ProfileSetting,
)

PROFILE = ConnectorProfile(
    sentence="See where visitors rage-click or hit dead clicks on your website, and pull Microsoft Clarity analytics exports.",
    asks=(
        "Which pages on my site get the most rage clicks?",
        "Show me the Clarity dashboard data for my project over the last three days.",
        "Which URLs have dead clicks that I should fix first?",
    ),
    example=ProfileExample(
        tool="clarity_get_url_click_metrics",
        arguments={},
        text="Returns rage-click and dead-click counts for each URL; nothing in Clarity changes.",
    ),
    purposes=(
        ProfilePurpose(
            purpose="Click metrics",
            can_do="Read rage-click and dead-click counts for each URL.",
            tools=("clarity_get_url_click_metrics",),
        ),
        ProfilePurpose(
            purpose="Data export",
            can_do="Retrieve the dashboard data insights of a Clarity project.",
            tools=("clarity_get_data_export",),
        ),
        ProfilePurpose(
            purpose="Knowledge graph",
            can_do="Load a Clarity data export into the knowledge graph.",
            tools=("clarity_ingest_insights",),
        ),
    ),
    settings=(
        ProfileSetting(
            name="CLARITY_TOKEN",
            required=True,
            meaning="The API token of your Clarity project.",
            example="your-clarity-api-token",
        ),
        ProfileSetting(
            name="CLARITY_URL",
            required=False,
            meaning="Base URL of the Clarity API, only needed to override the default.",
        ),
    ),
)

DECLARATION = ConnectorDeclaration.provides_nothing(
    profile=PROFILE,
    title="Clarity",
    dashboard=DashboardCard(
        widget_type="clarity",
        name="Microsoft Clarity",
        category="Data & Research",
        icon="line-chart",
        env_prefix="CLARITY",
    ),
)
