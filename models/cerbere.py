from datetime import datetime
from typing import Literal

from pydantic import BaseModel, computed_field


class Group(BaseModel):
    id: int
    name: str
    color_hex: str | None = None


class CapacityForecast(BaseModel):
    cpu_days_left: int | None = None
    mem_days_left: int | None = None
    cpu_will_reach_threshold: bool
    mem_will_reach_threshold: bool
    prediction_period_days: int
    threshold: float


class ClusterWithForecast(BaseModel):
    id: int
    name: str
    provider_type: str
    cpu_percentage: float | None = None
    memory_percentage: float | None = None
    num_hosts: int | None = None
    num_vms: int | None = None
    groups: list[Group] = []
    capacity_forecast: CapacityForecast | None = None


class AlertSummary(BaseModel):
    id: int
    rule_id: int | None = None
    rule_name: str | None = None
    asset_id: int
    asset_name: str | None = None
    asset_type: str | None = None
    asset_groups: list[str] = []
    state: Literal["active", "acknowledged", "resolved", "suppressed"]
    severity: Literal["info", "warning", "error", "critical"]
    title: str
    description: str | None = None
    metric_name: str
    metric_value: float
    threshold_value: float | None = None
    fired_at: datetime
    acknowledged_at: datetime | None = None
    resolved_at: datetime | None = None
    notification_count: int = 0


class PaginatedAlerts(BaseModel):
    items: list[AlertSummary]
    total: int
    num_pages: int
    page: int
    per_page: int


class VMRightSizingResult(BaseModel):
    id: int
    vm_id: int
    vm_name: str | None = None
    current_cpu: int
    current_memory_mb: int
    current_disk_gb: int
    recommended_cpu: int
    recommended_memory_mb: int
    recommended_disk_gb: int
    cpu_avg_usage: float | None = None
    cpu_peak_usage: float | None = None
    memory_avg_usage: float | None = None
    memory_peak_usage: float | None = None
    cpu_delta: int
    memory_mb_delta: int
    disk_gb_delta: int
    resize_status: Literal["optimal", "needs_resize"]
    cpu_action: Literal["no_change", "upgrade", "downgrade"]
    memory_action: Literal["no_change", "upgrade", "downgrade"]
    disk_action: Literal["no_change", "upgrade", "downgrade"]
    confidence: str | None = None
    notes: str | None = None
    groups: list[Group] = []

    @computed_field
    @property
    def cpu_oversupply_pct(self) -> float | None:
        if self.current_cpu and self.cpu_delta > 0:
            return round((self.cpu_delta / self.current_cpu) * 100, 1)
        return None

    @computed_field
    @property
    def memory_oversupply_pct(self) -> float | None:
        if self.current_memory_mb and self.memory_mb_delta > 0:
            return round((self.memory_mb_delta / self.current_memory_mb) * 100, 1)
        return None


class PaginatedVMRightSizing(BaseModel):
    items: list[VMRightSizingResult]
    total: int
    num_pages: int
    page: int
    per_page: int


class ComplianceCheckStat(BaseModel):
    check_id: int
    check_name: str
    provider_type: str
    check_type: str
    num_assets: int
    num_compliant_assets: int

    @computed_field
    @property
    def compliance_rate(self) -> float:
        if self.num_assets == 0:
            return 0.0
        return round((self.num_compliant_assets / self.num_assets) * 100, 1)
