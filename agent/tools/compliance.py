from langchain_core.tools import tool

from client.base import CerbereClientProtocol
from models.cerbere import ComplianceCheckStat


def make_compliance_tools(client: CerbereClientProtocol) -> list:

    @tool
    async def get_compliance_overview(
        provider_type: str | None = None,
        failing_only: bool = False,
    ) -> list[dict]:
        """
        Get an overview of all infrastructure compliance checks and their pass rates.

        Use this when the user asks about compliance posture, failing checks, or compliance rates.

        Args:
            provider_type: Filter by provider — "vmware", "nutanix", or "common".
            failing_only: If True, only return checks where compliance_rate < 100%.
        """
        raw = await client.get_compliance_stats()
        checks = [ComplianceCheckStat(**c) for c in raw]

        if provider_type:
            checks = [c for c in checks if c.provider_type == provider_type.lower()]
        if failing_only:
            checks = [c for c in checks if c.compliance_rate < 100.0]

        checks.sort(key=lambda c: c.compliance_rate)
        return [c.model_dump() for c in checks]

    @tool
    async def get_compliance_check_detail(check_id: int) -> dict:
        """
        Get full detail for a compliance check including non-compliant assets.

        Use this after get_compliance_overview to drill into a specific failing check.

        Args:
            check_id: The ID of the compliance check from get_compliance_overview results.
        """
        return await client.get_compliance_check_detail(check_id)

    return [get_compliance_overview, get_compliance_check_detail]
