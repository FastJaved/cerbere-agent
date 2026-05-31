from langchain_core.tools import tool

from client.base import CerbereClientProtocol
from models.cerbere import ClusterWithForecast


def make_capacity_tools(client: CerbereClientProtocol) -> list:

    @tool
    async def get_clusters_capacity_forecast(
        group_name: str | None = None,
        max_days_to_saturation: int | None = None,
    ) -> list[dict]:
        """
        Get capacity forecasts for infrastructure clusters.

        Use this when the user asks about clusters running out of CPU or memory,
        capacity planning timelines, or clusters approaching a threshold within N days.

        Args:
            group_name: Filter to clusters in this group (e.g. "PROD", "DR", "DEV").
            max_days_to_saturation: Only return clusters reaching threshold within this many days.
        """
        filter_groups = None
        if group_name:
            filter_groups = [
                {"filters": [{"field": "group_name", "operator": "eq", "value": group_name.upper()}]}
            ]

        raw = await client.get_clusters(filter_groups=filter_groups)
        clusters = [ClusterWithForecast(**c) for c in raw["items"]]

        forecasted = [
            c for c in clusters
            if c.capacity_forecast and (
                c.capacity_forecast.cpu_will_reach_threshold
                or c.capacity_forecast.mem_will_reach_threshold
            )
        ]

        if max_days_to_saturation is not None:
            forecasted = [
                c for c in forecasted
                if (
                    (c.capacity_forecast.cpu_days_left is not None and c.capacity_forecast.cpu_days_left <= max_days_to_saturation)
                    or (c.capacity_forecast.mem_days_left is not None and c.capacity_forecast.mem_days_left <= max_days_to_saturation)
                )
            ]

        def urgency_key(c: ClusterWithForecast) -> int:
            days = []
            if c.capacity_forecast.cpu_days_left is not None:
                days.append(c.capacity_forecast.cpu_days_left)
            if c.capacity_forecast.mem_days_left is not None:
                days.append(c.capacity_forecast.mem_days_left)
            return min(days) if days else 9999

        forecasted.sort(key=urgency_key)
        return [c.model_dump() for c in forecasted]

    return [get_clusters_capacity_forecast]
