# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Axyvora Compute Labs
"""Plug-in boundary between the open core and proprietary modules.

Open core (this repo, Apache-2.0) only ships the abstract interfaces and a
trivial reference implementation. Proprietary packages (e.g.
`tidecore_fleet`, `tidecore_thermal`) implement these and are
loaded at runtime if installed — they are never vendored here.
"""
from __future__ import annotations

import importlib
from abc import ABC, abstractmethod


class FleetOrchestrator(ABC):
    """Proprietary: places workloads across many ocean nodes by energy forecast."""

    @abstractmethod
    def report(self, node_id: str, telemetry: dict) -> None: ...

    @abstractmethod
    def assignments(self, node_id: str) -> list[str]: ...


class ThermalModel(ABC):
    """Proprietary: seawater heat-exchanger model -> max sustainable compute watts."""

    @abstractmethod
    def max_compute_w(self, water_c: float, pod_c: float) -> float: ...


class LocalOnlyOrchestrator(FleetOrchestrator):
    """Open reference: single node, runs whatever is configured locally."""

    def __init__(self, jobs: list[str] | None = None):
        self.jobs = jobs or []
        self.last: dict = {}

    def report(self, node_id, telemetry):
        self.last[node_id] = telemetry

    def assignments(self, node_id):
        return list(self.jobs)


class SimpleThermal(ThermalModel):
    """Open reference: linear derating above 45 C pod air."""

    def max_compute_w(self, water_c, pod_c):
        return 1e9 if pod_c < 45 else max(0.0, 1e9 * (1 - (pod_c - 45) / 15))


def load_plugin(module: str, cls: str, fallback):
    try:
        return getattr(importlib.import_module(module), cls)()
    except Exception:
        return fallback()
