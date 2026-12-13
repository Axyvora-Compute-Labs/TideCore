# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Axyvora Compute Labs
"""Power-aware scheduler: decide what the compute module may run right now.

Modes
  FULL      battery healthy or sun strong -> run all workloads
  ECO       medium battery -> batch jobs paused, services throttled
  SURVIVAL  low battery -> telemetry only, request clean shutdown
  SHUTDOWN  critical -> `sudo shutdown -h now` (controller LVD is the backstop)
"""
from __future__ import annotations

import subprocess
from dataclasses import dataclass
from enum import Enum


class Mode(str, Enum):
    FULL = "FULL"
    ECO = "ECO"
    SURVIVAL = "SURVIVAL"
    SHUTDOWN = "SHUTDOWN"


@dataclass
class Thresholds:
    full_soc: float = 70.0
    eco_soc: float = 55.0       # SLA: stay above 50 % for cycle life
    survival_soc: float = 50.0
    shutdown_v: float = 11.8    # under-load voltage; controller LVD ~11.1 V
    hysteresis: float = 3.0
    charging_a: float = -0.3    # net current below this = charging (negative)


@dataclass
class Job:
    name: str
    min_mode: Mode               # least-capable mode that still allows it
    start_cmd: list[str] | None = None
    stop_cmd: list[str] | None = None


ORDER = [Mode.SHUTDOWN, Mode.SURVIVAL, Mode.ECO, Mode.FULL]


class PowerScheduler:
    def __init__(self, thresholds: Thresholds | None = None, jobs: list[Job] | None = None,
                 dry_run: bool = True):
        self.t = thresholds or Thresholds()
        self.jobs = jobs or []
        self.mode = Mode.FULL
        self.dry_run = dry_run

    def decide(self, soc: float, bus_v: float, solar_w: float = 0.0) -> Mode:
        t, h = self.t, self.t.hysteresis
        if soc < t.survival_soc and bus_v < t.shutdown_v:
            return Mode.SHUTDOWN
        cur = ORDER.index(self.mode)

        def level_ok(mode: Mode, threshold: float) -> bool:
            # climbing to a higher mode needs `hysteresis` extra SoC
            extra = h if ORDER.index(mode) > cur else 0.0
            return soc >= threshold + extra

        if level_ok(Mode.FULL, t.full_soc) or (solar_w > 10 and soc >= t.eco_soc):
            return Mode.FULL
        if level_ok(Mode.ECO, t.eco_soc):
            return Mode.ECO
        return Mode.SURVIVAL

    def allowed(self, job: Job, mode: Mode | None = None) -> bool:
        return ORDER.index(mode or self.mode) >= ORDER.index(job.min_mode)

    def apply(self, mode: Mode) -> list[str]:
        actions = []
        if mode != self.mode:
            for job in self.jobs:
                was, now = self.allowed(job, self.mode), self.allowed(job, mode)
                if was and not now and job.stop_cmd:
                    actions.append(self._run(job.stop_cmd))
                elif now and not was and job.start_cmd:
                    actions.append(self._run(job.start_cmd))
            if mode == Mode.SHUTDOWN:
                actions.append(self._run(["sudo", "shutdown", "-h", "+1",
                                          "tidecore: battery critical"]))
            self.mode = mode
        return actions

    def _run(self, cmd: list[str]) -> str:
        line = " ".join(cmd)
        if not self.dry_run:
            subprocess.run(cmd, check=False)
        return line


def default_jobs() -> list[Job]:
    """Example systemd units; rename to your own services."""
    sc = ["sudo", "systemctl"]
    return [
        Job("telemetry", Mode.SURVIVAL),
        Job("inference-service", Mode.ECO, sc + ["start", "inference"], sc + ["stop", "inference"]),
        Job("batch-training", Mode.FULL, sc + ["start", "batch"], sc + ["stop", "batch"]),
    ]
