from langchain_core.tools import tool

from client.base import CerbereClientProtocol
from models.cerbere import AlertSummary


def make_alert_tools(client: CerbereClientProtocol) -> list:

    @tool
    async def get_active_alerts(
        severity: str | None = None,
        asset_type: str | None = None,
        limit: int = 20,
    ) -> list[dict]:
        """
        Get currently active alerts from the infrastructure.

        Use this when the user asks about current alerts, incidents, or what is broken.

        Args:
            severity: Filter by severity — "critical", "error", "warning", or "info".
            asset_type: Filter by asset type — "cluster", "virtual_machine", "host", etc.
            limit: Max number of alerts to return.
        """
        filter_groups = [
            {"filters": [{"field": "state", "operator": "eq", "value": "active"}]}
        ]
        if severity:
            filter_groups.append(
                {"filters": [{"field": "severity", "operator": "eq", "value": severity.lower()}]}
            )
        if asset_type:
            filter_groups.append(
                {"filters": [{"field": "asset_type", "operator": "eq", "value": asset_type.lower()}]}
            )

        raw = await client.get_alerts(per_page=limit, filter_groups=filter_groups)
        alerts = [AlertSummary(**a) for a in raw["items"]]

        severity_order = {"critical": 0, "error": 1, "warning": 2, "info": 3}
        alerts.sort(key=lambda a: (severity_order.get(a.severity, 9), a.fired_at))

        return [a.model_dump() for a in alerts]

    @tool
    async def get_alert_correlation(alert_id: int) -> dict:
        """
        Find alerts likely related to a given alert (same asset or time window).

        Use this after get_active_alerts to investigate root cause of a specific alert.

        Args:
            alert_id: The ID of the alert to find correlations for.
        """
        return await client.get_alert_correlated(alert_id)

    return [get_active_alerts, get_alert_correlation]
