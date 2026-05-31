from langchain_core.tools import tool

from client.base import CerbereClientProtocol
from models.cerbere import VMRightSizingResult


def make_right_sizing_tools(client: CerbereClientProtocol) -> list:

    @tool
    async def get_overprovisioned_vms(
        min_cpu_oversupply_pct: float | None = None,
        min_memory_oversupply_pct: float | None = None,
        limit: int = 20,
    ) -> list[dict]:
        """
        Find virtual machines that are over-provisioned (wasting CPU or memory).

        Use this when the user asks about oversized VMs, rightsizing opportunities, or cost optimization.

        Args:
            min_cpu_oversupply_pct: Only return VMs where CPU oversupply is at least this percentage.
            min_memory_oversupply_pct: Same threshold for memory oversupply.
            limit: Max number of VMs to return.
        """
        filter_groups = [
            {"filters": [{"field": "resize_status", "operator": "eq", "value": "needs_resize"}]}
        ]

        raw = await client.get_vm_rightsizing(per_page=limit * 2, filter_groups=filter_groups)
        vms = [VMRightSizingResult(**v) for v in raw["items"]]

        if min_cpu_oversupply_pct is not None:
            vms = [v for v in vms if v.cpu_oversupply_pct is not None and v.cpu_oversupply_pct >= min_cpu_oversupply_pct]
        if min_memory_oversupply_pct is not None:
            vms = [v for v in vms if v.memory_oversupply_pct is not None and v.memory_oversupply_pct >= min_memory_oversupply_pct]

        vms.sort(key=lambda v: v.cpu_oversupply_pct or 0, reverse=True)
        return [v.model_dump() for v in vms[:limit]]

    return [get_overprovisioned_vms]
