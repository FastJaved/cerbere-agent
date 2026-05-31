import copy
from typing import Any

from demo.fixtures import ALERTS, CLUSTERS, COMPLIANCE_STATS, CORRELATED_ALERTS, VM_RIGHTSIZING


class MockCerbereClient:

    async def get_clusters(
        self,
        page: int = 1,
        per_page: int = 100,
        filter_groups: list[dict] | None = None,
    ) -> dict[str, Any]:
        result = copy.deepcopy(CLUSTERS)
        if filter_groups:
            group_names = _extract_group_name_filters(filter_groups)
            if group_names:
                result["items"] = [
                    c for c in result["items"]
                    if any(g["name"].upper() in group_names for g in c.get("groups", []))
                ]
                result["total"] = len(result["items"])
        return result

    async def get_alerts(
        self,
        page: int = 1,
        per_page: int = 50,
        filter_groups: list[dict] | None = None,
    ) -> dict[str, Any]:
        result = copy.deepcopy(ALERTS)
        if filter_groups:
            state_filter = _extract_field_filter(filter_groups, "state")
            severity_filter = _extract_field_filter(filter_groups, "severity")
            asset_type_filter = _extract_field_filter(filter_groups, "asset_type")
            items = result["items"]
            if state_filter:
                items = [a for a in items if a["state"] in state_filter]
            if severity_filter:
                items = [a for a in items if a["severity"] in severity_filter]
            if asset_type_filter:
                items = [a for a in items if a.get("asset_type") in asset_type_filter]
            result["items"] = items
            result["total"] = len(items)
        return result

    async def get_alert_correlated(self, alert_id: int) -> dict[str, Any]:
        correlated = CORRELATED_ALERTS.get(alert_id, [])
        return {"alert_id": alert_id, "correlated_alerts": copy.deepcopy(correlated)}

    async def get_vm_rightsizing(
        self,
        page: int = 1,
        per_page: int = 100,
        filter_groups: list[dict] | None = None,
    ) -> dict[str, Any]:
        result = copy.deepcopy(VM_RIGHTSIZING)
        if filter_groups:
            status_filter = _extract_field_filter(filter_groups, "resize_status")
            if status_filter:
                result["items"] = [
                    v for v in result["items"] if v["resize_status"] in status_filter
                ]
                result["total"] = len(result["items"])
        return result

    async def get_compliance_stats(self) -> list[dict[str, Any]]:
        return copy.deepcopy(COMPLIANCE_STATS)

    async def get_compliance_check_detail(self, check_id: int) -> dict[str, Any]:
        stat = next((s for s in COMPLIANCE_STATS if s["check_id"] == check_id), None)
        if not stat:
            return {"error": f"Check {check_id} not found"}
        return {
            "check_id": stat["check_id"],
            "check_name": stat["check_name"],
            "provider_type": stat["provider_type"],
            "check_description": f"Verifies that {stat['check_name']} is correctly configured.",
            "asset_type": stat["check_type"],
            "total_assets": stat["num_assets"],
            "compliance_rate": round(
                stat["num_compliant_assets"] / stat["num_assets"] * 100, 1
            ) if stat["num_assets"] else 0.0,
            "non_compliant_assets": [],
        }

    async def ping(self) -> bool:
        return True


def _extract_group_name_filters(filter_groups: list[dict]) -> set[str]:
    names: set[str] = set()
    for group in filter_groups:
        for f in group.get("filters", []):
            if f.get("field") in ("group_name", "group"):
                names.add(str(f.get("value", "")).upper())
    return names


def _extract_field_filter(filter_groups: list[dict], field: str) -> set[str]:
    values: set[str] = set()
    for group in filter_groups:
        for f in group.get("filters", []):
            if f.get("field") == field:
                val = f.get("value")
                if isinstance(val, list):
                    values.update(str(v) for v in val)
                elif val is not None:
                    values.add(str(val))
    return values
