"""
Real HTTP client for cerbere-api.
Paths verified against https://app.flo8t.com/api/swagger.json
"""

from __future__ import annotations

from typing import Any

import httpx

from config import settings


class CerbereAPIClient:
    def __init__(self) -> None:
        self._headers = {
            "Authorization": f"Bearer {settings.cerbere_jwt_token}",
            "Content-Type": "application/json",
        }
        self._client = httpx.AsyncClient(
            base_url=settings.cerbere_api_url,
            headers=self._headers,
            timeout=30.0,
        )

    async def close(self) -> None:
        await self._client.aclose()

    def _filter_body(self, page: int, per_page: int, filter_groups: list[dict] | None) -> dict[str, Any]:
        body: dict[str, Any] = {"page": page, "per_page": per_page}
        if filter_groups:
            body["filter_groups"] = filter_groups
        return body

    async def get_clusters(self, page: int = 1, per_page: int = 100, filter_groups: list[dict] | None = None) -> dict[str, Any]:
        response = await self._client.post(
            "/api/assets/clusters",
            json=self._filter_body(page, per_page, filter_groups),
        )
        response.raise_for_status()
        data = response.json()
        # Normalise: live API returns a list directly, mock returns {items, total}
        if isinstance(data, list):
            return {"items": data, "total": len(data)}
        return data

    async def get_alerts(self, page: int = 1, per_page: int = 50, filter_groups: list[dict] | None = None) -> dict[str, Any]:
        response = await self._client.post(
            "/api/alerts/",
            json=self._filter_body(page, per_page, filter_groups),
        )
        response.raise_for_status()
        return response.json()

    async def get_alert_correlated(self, alert_id: int) -> dict[str, Any]:
        response = await self._client.get(f"/api/alerts/{alert_id}/correlated")
        response.raise_for_status()
        return response.json()

    async def get_vm_rightsizing(self, page: int = 1, per_page: int = 100, filter_groups: list[dict] | None = None) -> dict[str, Any]:
        response = await self._client.post(
            "/api/right_sizing/virtual-machines",
            json=self._filter_body(page, per_page, filter_groups),
        )
        response.raise_for_status()
        data = response.json()
        if isinstance(data, list):
            return {"items": data, "total": len(data)}
        return data

    async def get_compliance_stats(self) -> list[dict[str, Any]]:
        response = await self._client.post("/api/compliance/statistics", json={})
        response.raise_for_status()
        data = response.json()
        return data if isinstance(data, list) else data.get("items", [])

    async def get_compliance_check_detail(self, check_id: int) -> dict[str, Any]:
        response = await self._client.get(f"/api/compliance/check/{check_id}")
        response.raise_for_status()
        return response.json()

    async def ping(self) -> bool:
        try:
            response = await self._client.get("/api/health", timeout=5.0)
            return response.status_code == 200
        except httpx.HTTPError:
            return False
