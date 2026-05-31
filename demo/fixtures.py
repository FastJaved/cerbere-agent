"""
Demo fixture data — realistic mock responses that match cerbere-api's exact JSON shapes.

Designed so all 4 agent scenarios produce interesting answers:
  1. Capacity  — 3 PROD clusters have < 180 days CPU runway
  2. Incident  — 5 alerts all point to prod-cluster-01 (correlation scenario)
  3. Right-sizing — 5 VMs with > 50% CPU oversupply
  4. RAG        — handled by sample docs (auto-ingested on startup)
"""

from datetime import datetime, timezone


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


# ---------------------------------------------------------------------------
# Clusters
# 8 clusters across 3 groups: PROD (4), DR (2), DEV (2)
# CPU forecast story: prod-cluster-01 is critical (45 days), -02 is warning (120 days)
# ---------------------------------------------------------------------------

CLUSTERS = {
    "items": [
        {
            "id": 1, "name": "prod-cluster-01", "provider_type": "vmware",
            "cpu_percentage": 87.3, "memory_percentage": 72.1,
            "num_hosts": 6, "num_vms": 48,
            "groups": [{"id": 1, "name": "PROD", "color_hex": "#e53e3e"}],
            "capacity_forecast": {
                "cpu_days_left": 45,
                "mem_days_left": None,
                "cpu_will_reach_threshold": True,
                "mem_will_reach_threshold": False,
                "prediction_period_days": 180,
                "threshold": 90.0,
            },
        },
        {
            "id": 2, "name": "prod-cluster-02", "provider_type": "vmware",
            "cpu_percentage": 74.8, "memory_percentage": 81.5,
            "num_hosts": 4, "num_vms": 32,
            "groups": [{"id": 1, "name": "PROD", "color_hex": "#e53e3e"}],
            "capacity_forecast": {
                "cpu_days_left": 120,
                "mem_days_left": 28,
                "cpu_will_reach_threshold": True,
                "mem_will_reach_threshold": True,
                "prediction_period_days": 180,
                "threshold": 90.0,
            },
        },
        {
            "id": 3, "name": "prod-cluster-03", "provider_type": "nutanix",
            "cpu_percentage": 61.2, "memory_percentage": 55.0,
            "num_hosts": 4, "num_vms": 24,
            "groups": [{"id": 1, "name": "PROD", "color_hex": "#e53e3e"}],
            "capacity_forecast": {
                "cpu_days_left": 155,
                "mem_days_left": None,
                "cpu_will_reach_threshold": True,
                "mem_will_reach_threshold": False,
                "prediction_period_days": 180,
                "threshold": 90.0,
            },
        },
        {
            "id": 4, "name": "prod-cluster-04", "provider_type": "vmware",
            "cpu_percentage": 38.4, "memory_percentage": 42.7,
            "num_hosts": 3, "num_vms": 18,
            "groups": [{"id": 1, "name": "PROD", "color_hex": "#e53e3e"}],
            "capacity_forecast": {
                "cpu_days_left": None,
                "mem_days_left": None,
                "cpu_will_reach_threshold": False,
                "mem_will_reach_threshold": False,
                "prediction_period_days": 180,
                "threshold": 90.0,
            },
        },
        {
            "id": 5, "name": "dr-cluster-01", "provider_type": "vmware",
            "cpu_percentage": 22.1, "memory_percentage": 31.4,
            "num_hosts": 4, "num_vms": 12,
            "groups": [{"id": 2, "name": "DR", "color_hex": "#d69e2e"}],
            "capacity_forecast": None,
        },
        {
            "id": 6, "name": "dr-cluster-02", "provider_type": "nutanix",
            "cpu_percentage": 18.6, "memory_percentage": 24.3,
            "num_hosts": 3, "num_vms": 8,
            "groups": [{"id": 2, "name": "DR", "color_hex": "#d69e2e"}],
            "capacity_forecast": None,
        },
        {
            "id": 7, "name": "dev-cluster-01", "provider_type": "vmware",
            "cpu_percentage": 55.3, "memory_percentage": 61.8,
            "num_hosts": 2, "num_vms": 30,
            "groups": [{"id": 3, "name": "DEV", "color_hex": "#38a169"}],
            "capacity_forecast": None,
        },
        {
            "id": 8, "name": "dev-cluster-02", "provider_type": "vmware",
            "cpu_percentage": 43.1, "memory_percentage": 48.9,
            "num_hosts": 2, "num_vms": 22,
            "groups": [{"id": 3, "name": "DEV", "color_hex": "#38a169"}],
            "capacity_forecast": None,
        },
    ],
    "total": 8,
    "num_pages": 1,
    "page": 1,
    "per_page": 100,
}


# ---------------------------------------------------------------------------
# Alerts
# 15 total. 5 are all on prod-cluster-01 / its VMs — the correlation scenario.
# ---------------------------------------------------------------------------

ALERTS = {
    "items": [
        # --- prod-cluster-01 incident cluster (5 alerts) ---
        {
            "id": 101, "rule_id": 10, "rule_name": "CPU High",
            "asset_id": 1, "asset_name": "prod-cluster-01", "asset_type": "cluster",
            "asset_groups": ["PROD"],
            "state": "active", "severity": "critical",
            "title": "CPU usage critical on prod-cluster-01",
            "description": "CPU usage has exceeded 85% for over 30 minutes.",
            "metric_name": "cpu_usage_percent", "metric_value": 87.3, "threshold_value": 85.0,
            "fired_at": "2026-05-30T08:14:00+00:00",
            "notification_count": 3,
        },
        {
            "id": 102, "rule_id": 11, "rule_name": "VM CPU High",
            "asset_id": 101, "asset_name": "prod-vm-web-01", "asset_type": "virtual_machine",
            "asset_groups": ["PROD"],
            "state": "active", "severity": "critical",
            "title": "CPU saturation on prod-vm-web-01",
            "description": "VM has been running at 95%+ CPU for 45 minutes.",
            "metric_name": "cpu_usage_percent", "metric_value": 96.1, "threshold_value": 90.0,
            "fired_at": "2026-05-30T08:02:00+00:00",
            "notification_count": 4,
        },
        {
            "id": 103, "rule_id": 11, "rule_name": "VM CPU High",
            "asset_id": 102, "asset_name": "prod-vm-app-03", "asset_type": "virtual_machine",
            "asset_groups": ["PROD"],
            "state": "active", "severity": "error",
            "title": "CPU saturation on prod-vm-app-03",
            "description": "VM CPU above threshold.",
            "metric_name": "cpu_usage_percent", "metric_value": 91.4, "threshold_value": 90.0,
            "fired_at": "2026-05-30T08:07:00+00:00",
            "notification_count": 2,
        },
        {
            "id": 104, "rule_id": 12, "rule_name": "Memory High",
            "asset_id": 103, "asset_name": "prod-vm-db-02", "asset_type": "virtual_machine",
            "asset_groups": ["PROD"],
            "state": "active", "severity": "warning",
            "title": "Memory pressure on prod-vm-db-02",
            "description": "Memory usage above 80%, risk of swapping.",
            "metric_name": "memory_usage_percent", "metric_value": 83.7, "threshold_value": 80.0,
            "fired_at": "2026-05-30T07:55:00+00:00",
            "notification_count": 1,
        },
        {
            "id": 105, "rule_id": 20, "rule_name": "Capacity Warning",
            "asset_id": 1, "asset_name": "prod-cluster-01", "asset_type": "cluster",
            "asset_groups": ["PROD"],
            "state": "active", "severity": "warning",
            "title": "Capacity runway < 60 days on prod-cluster-01",
            "description": "Forecast predicts CPU threshold breach in 45 days.",
            "metric_name": "cpu_days_left", "metric_value": 45.0, "threshold_value": 60.0,
            "fired_at": "2026-05-29T06:00:00+00:00",
            "notification_count": 1,
        },
        # --- Other alerts on different assets ---
        {
            "id": 106, "rule_id": 10, "rule_name": "CPU High",
            "asset_id": 2, "asset_name": "prod-cluster-02", "asset_type": "cluster",
            "asset_groups": ["PROD"],
            "state": "active", "severity": "warning",
            "title": "Memory runway < 30 days on prod-cluster-02",
            "description": "Memory threshold will be reached in 28 days.",
            "metric_name": "mem_days_left", "metric_value": 28.0, "threshold_value": 30.0,
            "fired_at": "2026-05-29T06:00:00+00:00",
            "notification_count": 1,
        },
        {
            "id": 107, "rule_id": 13, "rule_name": "Datastore Low",
            "asset_id": 201, "asset_name": "prod-ds-01", "asset_type": "datastore",
            "asset_groups": ["PROD"],
            "state": "acknowledged", "severity": "warning",
            "title": "Datastore utilization above 80%",
            "description": "prod-ds-01 is at 82% capacity.",
            "metric_name": "storage_usage_percent", "metric_value": 82.1, "threshold_value": 80.0,
            "fired_at": "2026-05-28T14:22:00+00:00",
            "acknowledged_at": "2026-05-28T15:10:00+00:00",
            "notification_count": 2,
        },
        {
            "id": 108, "rule_id": 14, "rule_name": "VM Memory High",
            "asset_id": 110, "asset_name": "dev-vm-test-07", "asset_type": "virtual_machine",
            "asset_groups": ["DEV"],
            "state": "active", "severity": "info",
            "title": "Memory usage elevated on dev-vm-test-07",
            "description": "Memory at 71%, monitoring.",
            "metric_name": "memory_usage_percent", "metric_value": 71.2, "threshold_value": 70.0,
            "fired_at": "2026-05-30T09:30:00+00:00",
            "notification_count": 1,
        },
        {
            "id": 109, "rule_id": 15, "rule_name": "Node Not Ready",
            "asset_id": 301, "asset_name": "k8s-node-03", "asset_type": "kubernetes_node",
            "asset_groups": ["PROD"],
            "state": "resolved", "severity": "critical",
            "title": "Kubernetes node k8s-node-03 not ready",
            "description": "Node reported NotReady for 5 minutes. Auto-recovered.",
            "metric_name": "node_ready", "metric_value": 0.0, "threshold_value": 1.0,
            "fired_at": "2026-05-30T07:10:00+00:00",
            "resolved_at": "2026-05-30T07:18:00+00:00",
            "notification_count": 2,
        },
        {
            "id": 110, "rule_id": 16, "rule_name": "Snapshot Age",
            "asset_id": 104, "asset_name": "prod-vm-app-05", "asset_type": "virtual_machine",
            "asset_groups": ["PROD"],
            "state": "active", "severity": "warning",
            "title": "Snapshot older than 7 days on prod-vm-app-05",
            "description": "Snapshot 'pre-patch-2026-05-22' is 8 days old.",
            "metric_name": "snapshot_age_days", "metric_value": 8.0, "threshold_value": 7.0,
            "fired_at": "2026-05-30T00:00:00+00:00",
            "notification_count": 1,
        },
    ],
    "total": 10,
    "num_pages": 1,
    "page": 1,
    "per_page": 50,
}


# ---------------------------------------------------------------------------
# Alert correlation — called with alert_id=101 (prod-cluster-01 CPU critical)
# Returns the other alerts that fired around the same time on the same asset/cluster
# ---------------------------------------------------------------------------

CORRELATED_ALERTS: dict[int, list[dict]] = {
    101: [
        ALERTS["items"][1],  # id=102 prod-vm-web-01
        ALERTS["items"][2],  # id=103 prod-vm-app-03
        ALERTS["items"][3],  # id=104 prod-vm-db-02
        ALERTS["items"][4],  # id=105 capacity warning
    ],
}


# ---------------------------------------------------------------------------
# VM Right-sizing
# 5 VMs with > 50% CPU oversupply — for the right-sizing scenario
# ---------------------------------------------------------------------------

VM_RIGHTSIZING = {
    "items": [
        {
            "id": 1, "vm_id": 201, "vm_name": "prod-vm-batch-01",
            "current_cpu": 16, "recommended_cpu": 4,
            "current_memory_mb": 32768, "recommended_memory_mb": 16384,
            "current_disk_gb": 200, "recommended_disk_gb": 200,
            "cpu_avg_usage": 8.2, "cpu_peak_usage": 22.4,
            "memory_avg_usage": 41.5, "memory_peak_usage": 55.0,
            "cpu_delta": 12, "memory_mb_delta": 16384, "disk_gb_delta": 0,
            "resize_status": "needs_resize",
            "cpu_action": "downgrade", "memory_action": "downgrade", "disk_action": "no_change",
            "confidence": "high", "notes": "Batch job VM — low average, occasional bursts.",
            "groups": [{"id": 1, "name": "PROD", "color_hex": "#e53e3e"}],
        },
        {
            "id": 2, "vm_id": 202, "vm_name": "dev-vm-idle-03",
            "current_cpu": 8, "recommended_cpu": 2,
            "current_memory_mb": 16384, "recommended_memory_mb": 4096,
            "current_disk_gb": 100, "recommended_disk_gb": 100,
            "cpu_avg_usage": 3.1, "cpu_peak_usage": 11.2,
            "memory_avg_usage": 18.3, "memory_peak_usage": 24.1,
            "cpu_delta": 6, "memory_mb_delta": 12288, "disk_gb_delta": 0,
            "resize_status": "needs_resize",
            "cpu_action": "downgrade", "memory_action": "downgrade", "disk_action": "no_change",
            "confidence": "high", "notes": None,
            "groups": [{"id": 3, "name": "DEV", "color_hex": "#38a169"}],
        },
        {
            "id": 3, "vm_id": 203, "vm_name": "prod-vm-report-02",
            "current_cpu": 12, "recommended_cpu": 4,
            "current_memory_mb": 24576, "recommended_memory_mb": 8192,
            "current_disk_gb": 150, "recommended_disk_gb": 150,
            "cpu_avg_usage": 11.4, "cpu_peak_usage": 28.6,
            "memory_avg_usage": 28.7, "memory_peak_usage": 35.2,
            "cpu_delta": 8, "memory_mb_delta": 16384, "disk_gb_delta": 0,
            "resize_status": "needs_resize",
            "cpu_action": "downgrade", "memory_action": "downgrade", "disk_action": "no_change",
            "confidence": "medium", "notes": "Weekly reporting workload — monthly spike.",
            "groups": [{"id": 1, "name": "PROD", "color_hex": "#e53e3e"}],
        },
        {
            "id": 4, "vm_id": 204, "vm_name": "dev-vm-build-01",
            "current_cpu": 8, "recommended_cpu": 3,
            "current_memory_mb": 16384, "recommended_memory_mb": 8192,
            "current_disk_gb": 80, "recommended_disk_gb": 80,
            "cpu_avg_usage": 14.2, "cpu_peak_usage": 38.9,
            "memory_avg_usage": 45.1, "memory_peak_usage": 52.0,
            "cpu_delta": 5, "memory_mb_delta": 8192, "disk_gb_delta": 0,
            "resize_status": "needs_resize",
            "cpu_action": "downgrade", "memory_action": "downgrade", "disk_action": "no_change",
            "confidence": "medium", "notes": None,
            "groups": [{"id": 3, "name": "DEV", "color_hex": "#38a169"}],
        },
        {
            "id": 5, "vm_id": 205, "vm_name": "prod-vm-legacy-db",
            "current_cpu": 32, "recommended_cpu": 8,
            "current_memory_mb": 65536, "recommended_memory_mb": 32768,
            "current_disk_gb": 500, "recommended_disk_gb": 500,
            "cpu_avg_usage": 6.8, "cpu_peak_usage": 18.3,
            "memory_avg_usage": 38.4, "memory_peak_usage": 49.2,
            "cpu_delta": 24, "memory_mb_delta": 32768, "disk_gb_delta": 0,
            "resize_status": "needs_resize",
            "cpu_action": "downgrade", "memory_action": "downgrade", "disk_action": "no_change",
            "confidence": "high", "notes": "Legacy DB — migrated to cloud, now mostly idle.",
            "groups": [{"id": 1, "name": "PROD", "color_hex": "#e53e3e"}],
        },
        # A few optimal VMs so not everything is flagged
        {
            "id": 6, "vm_id": 206, "vm_name": "prod-vm-web-01",
            "current_cpu": 8, "recommended_cpu": 8,
            "current_memory_mb": 16384, "recommended_memory_mb": 16384,
            "current_disk_gb": 100, "recommended_disk_gb": 100,
            "cpu_avg_usage": 68.3, "cpu_peak_usage": 89.1,
            "memory_avg_usage": 71.2, "memory_peak_usage": 82.4,
            "cpu_delta": 0, "memory_mb_delta": 0, "disk_gb_delta": 0,
            "resize_status": "optimal",
            "cpu_action": "no_change", "memory_action": "no_change", "disk_action": "no_change",
            "confidence": "high", "notes": None,
            "groups": [{"id": 1, "name": "PROD", "color_hex": "#e53e3e"}],
        },
    ],
    "total": 6,
    "num_pages": 1,
    "page": 1,
    "per_page": 100,
}


# ---------------------------------------------------------------------------
# Compliance statistics
# 3 failing checks with banking-relevant names
# ---------------------------------------------------------------------------

COMPLIANCE_STATS = [
    {
        "check_id": 1, "check_name": "VM Tools Running",
        "provider_type": "vmware", "check_type": "virtual_machine",
        "num_assets": 82, "num_compliant_assets": 82,
    },
    {
        "check_id": 2, "check_name": "Snapshot Retention Policy",
        "provider_type": "vmware", "check_type": "virtual_machine",
        "num_assets": 82, "num_compliant_assets": 69,
    },
    {
        "check_id": 3, "check_name": "Encryption at Rest",
        "provider_type": "common", "check_type": "virtual_machine",
        "num_assets": 122, "num_compliant_assets": 98,
    },
    {
        "check_id": 4, "check_name": "Audit Logging Enabled",
        "provider_type": "common", "check_type": "virtual_machine",
        "num_assets": 122, "num_compliant_assets": 107,
    },
    {
        "check_id": 5, "check_name": "Host Patch Level",
        "provider_type": "vmware", "check_type": "host",
        "num_assets": 21, "num_compliant_assets": 21,
    },
    {
        "check_id": 6, "check_name": "Cluster HA Enabled",
        "provider_type": "vmware", "check_type": "cluster",
        "num_assets": 6, "num_compliant_assets": 6,
    },
    {
        "check_id": 7, "check_name": "Network Isolation Policy",
        "provider_type": "common", "check_type": "virtual_machine",
        "num_assets": 122, "num_compliant_assets": 116,
    },
    {
        "check_id": 8, "check_name": "Backup Policy Enforced",
        "provider_type": "common", "check_type": "virtual_machine",
        "num_assets": 82, "num_compliant_assets": 75,
    },
]
