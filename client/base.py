from typing import Any, Protocol


class CerbereClientProtocol(Protocol):

    async def get_clusters(
        self,
        page: int = 1,
        per_page: int = 100,
        filter_groups: list[dict] | None = None,
    ) -> dict[str, Any]: ...

    async def get_alerts(
        self,
        page: int = 1,
        per_page: int = 50,
        filter_groups: list[dict] | None = None,
    ) -> dict[str, Any]: ...

    async def get_alert_correlated(self, alert_id: int) -> dict[str, Any]: ...

    async def get_vm_rightsizing(
        self,
        page: int = 1,
        per_page: int = 100,
        filter_groups: list[dict] | None = None,
    ) -> dict[str, Any]: ...

    async def get_compliance_stats(self) -> list[dict[str, Any]]: ...

    async def get_compliance_check_detail(self, check_id: int) -> dict[str, Any]: ...

    async def ping(self) -> bool: ...
