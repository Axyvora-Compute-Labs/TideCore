# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Axyvora Compute Labs
"""Battery state-of-charge estimation: coulomb counting + rest-voltage correction."""
from __future__ import annotations

from bisect import bisect_left
from dataclasses import dataclass, field

# 12 V sealed lead-acid open-circuit voltage (at rest >= 2 h, 25 C) -> SoC %
SLA_OCV = [(10.50, 0), (11.31, 10), (11.58, 20), (11.75, 30), (11.90, 40),
           (12.06, 50), (12.20, 60), (12.32, 70), (12.42, 80), (12.50, 90), (12.70, 100)]

# 12.8 V LiFePO4 (4S) — very flat curve, so coulomb counting dominates
LFP_OCV = [(10.0, 0), (12.0, 9), (12.5, 14), (12.8, 17), (12.9, 20), (13.0, 30),
           (13.05, 40), (13.1, 50), (13.2, 70), (13.3, 90), (13.6, 100)]


def soc_from_ocv(v: float, table=SLA_OCV) -> float:
    vs = [p[0] for p in table]
    if v <= vs[0]:
        return 0.0
    if v >= vs[-1]:
        return 100.0
    k = bisect_left(vs, v)
    (v0, s0), (v1, s1) = table[k - 1], table[k]
    return s0 + (s1 - s0) * (v - v0) / (v1 - v0)


@dataclass
class SocEstimator:
    capacity_ah: float = 7.0
    soc: float = 80.0               # %
    chem: str = "SLA"
    rest_current_a: float = 0.05    # below this the pack is "resting"
    rest_needed_s: float = 1800
    _rest_s: float = field(default=0.0, init=False)

    def update(self, current_a: float, voltage: float, dt_s: float) -> float:
        """current_a > 0 means discharge (into the load)."""
        self.soc -= current_a * dt_s / 3600 / self.capacity_ah * 100
        if abs(current_a) < self.rest_current_a:
            self._rest_s += dt_s
            if self._rest_s >= self.rest_needed_s:
                table = SLA_OCV if self.chem == "SLA" else LFP_OCV
                # blend slowly toward the rest-voltage estimate
                self.soc = 0.9 * self.soc + 0.1 * soc_from_ocv(voltage, table)
        else:
            self._rest_s = 0.0
        self.soc = min(100.0, max(0.0, self.soc))
        return self.soc
