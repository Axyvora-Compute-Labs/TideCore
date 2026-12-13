# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Axyvora Compute Labs
"""Energy & resource model for every phase of the solar compute module.

All figures are planning estimates. Replace the defaults with numbers you
measure in Phase 0 (INA219 logs) before you commit to Phase 1 hardware.
"""
from __future__ import annotations

from dataclasses import dataclass, field, asdict


@dataclass
class SolarSpec:
    panel_w: float                 # nameplate STC watts
    peak_sun_hours: float = 5.0    # site average (coastal India ~4.5-5.5)
    controller: str = "PWM"        # PWM or MPPT
    derate: float = 0.85           # heat, soiling, salt film, wiring

    @property
    def controller_eff(self) -> float:
        # PWM clamps an ~18 V Vmp panel to battery voltage (~13 V): ~25 % lost
        return 0.75 if self.controller.upper() == "PWM" else 0.95


@dataclass
class BatterySpec:
    nominal_v: float
    capacity_ah: float
    chem: str = "SLA"              # SLA or LFP

    @property
    def energy_wh(self) -> float:
        return self.nominal_v * self.capacity_ah

    @property
    def usable_frac(self) -> float:
        return 0.5 if self.chem == "SLA" else 0.8   # SLA: 50 % DoD for cycle life

    @property
    def charge_eff(self) -> float:
        return 0.85 if self.chem == "SLA" else 0.96

    @property
    def usable_wh(self) -> float:
        return self.energy_wh * self.usable_frac


@dataclass
class Load:
    name: str
    watts: float                   # average watts at the device
    hours_per_day: float = 24.0
    rail: str = "5V"               # which converter feeds it


@dataclass
class ModuleSpec:
    name: str
    phase: str
    solar: SolarSpec
    battery: BatterySpec
    loads: list[Load] = field(default_factory=list)
    converter_eff: float = 0.88    # buck / DC-DC efficiency
    overhead_w: float = 0.2        # controller self-consumption, sensors

    # ---------- derived numbers ----------
    def harvest_wh_day(self) -> float:
        s = self.solar
        return s.panel_w * s.peak_sun_hours * s.controller_eff * s.derate

    def stored_wh_day(self) -> float:
        return self.harvest_wh_day() * self.battery.charge_eff

    def load_w_at_battery(self) -> float:
        return sum(l.watts for l in self.loads) / self.converter_eff + self.overhead_w

    def demand_wh_day(self) -> float:
        dev = sum(l.watts * l.hours_per_day for l in self.loads)
        return dev / self.converter_eff + self.overhead_w * 24

    def energy_margin(self) -> float:
        """>1.0 means the panel covers the daily load. Aim for >=1.3."""
        return self.stored_wh_day() / self.demand_wh_day()

    def autonomy_h(self) -> float:
        """Hours the battery alone can run the full load (no sun)."""
        return self.battery.usable_wh / self.load_w_at_battery()

    def sustainable_full_power_h(self) -> float:
        """Hours/day the full load can run on the solar budget alone."""
        return min(24.0, self.stored_wh_day() / self.load_w_at_battery())

    def panel_needed_w(self, margin: float = 1.3) -> float:
        s, b = self.solar, self.battery
        per_w = s.peak_sun_hours * s.controller_eff * s.derate * b.charge_eff
        return margin * self.demand_wh_day() / per_w

    def summary(self) -> dict:
        return {
            "module": self.name,
            "phase": self.phase,
            "panel_W": self.solar.panel_w,
            "controller": self.solar.controller,
            "battery": f"{self.battery.nominal_v:g} V {self.battery.capacity_ah:g} Ah {self.battery.chem}",
            "battery_usable_Wh": round(self.battery.usable_wh, 1),
            "load_W_at_battery": round(self.load_w_at_battery(), 2),
            "harvest_Wh_day": round(self.harvest_wh_day(), 1),
            "stored_Wh_day": round(self.stored_wh_day(), 1),
            "demand_Wh_day": round(self.demand_wh_day(), 1),
            "energy_margin": round(self.energy_margin(), 2),
            "autonomy_h": round(self.autonomy_h(), 1),
            "full_power_h_per_day": round(self.sustainable_full_power_h(), 1),
            "panel_needed_W_for_1.3x": round(self.panel_needed_w(), 0),
        }


# ---------------- reference modules per phase ----------------

def phase0_bench_kit() -> ModuleSpec:
    """The kit on the bench today: 20 W panel, PWM 10 A, 12 V 7 Ah SLA."""
    return ModuleSpec(
        name="Shoreline bench kit", phase="Phase 0 · Shoreline — bench experiment",
        solar=SolarSpec(20, 5.0, "PWM"),
        battery=BatterySpec(12, 7, "SLA"),
        loads=[Load("SBC (Raspberry Pi 4 class, avg)", 4.0),
               Load("5-port Ethernet switch", 1.5)],
        converter_eff=0.88, overhead_w=0.15)


def phase0_duty_cycled() -> ModuleSpec:
    m = phase0_bench_kit()
    m.name = "Shoreline bench kit (duty-cycled)"
    dev_w = sum(l.watts for l in m.loads) / m.converter_eff
    budget = m.stored_wh_day() / 1.3 - m.overhead_w * 24     # keep 1.3x margin
    hours = int(budget / dev_w * 10) / 10                    # round down
    for l in m.loads:
        l.hours_per_day = hours
    return m


def phase1_tank_prototype() -> ModuleSpec:
    return ModuleSpec(
        name="Harbor sealed pod", phase="Phase 1 · Harbor — sealed pod, tank & dock tests",
        solar=SolarSpec(100, 5.0, "MPPT"),
        battery=BatterySpec(12.8, 50, "LFP"),
        loads=[Load("SBC / Jetson Orin Nano (7 W mode)", 7.0),
               Load("Ethernet switch + PoE sensor", 2.0),
               Load("Leak/temp/pressure sensors + MCU", 0.5)],
        converter_eff=0.92, overhead_w=0.3)


def phase2_buoy_pilot() -> ModuleSpec:
    return ModuleSpec(
        name="Coastal buoy pilot", phase="Phase 2 · Coastal — moored near-shore pilot",
        solar=SolarSpec(400, 5.0, "MPPT"),
        battery=BatterySpec(25.6, 200, "LFP"),
        loads=[Load("Jetson Orin NX (25 W mode, avg)", 20.0),
               Load("Comms (LTE / fibre media converter)", 5.0),
               Load("Env. sensors + nav light + MCU", 3.0)],
        converter_eff=0.93, overhead_w=1.0)


def product_oc_edge() -> ModuleSpec:
    return ModuleSpec(
        name="TideCore Edge", phase="Phase 3 · Bluewater — product: edge node",
        solar=SolarSpec(600, 5.0, "MPPT"),
        battery=BatterySpec(25.6, 300, "LFP"),
        loads=[Load("2x Orin NX compute", 35.0),
               Load("Comms + switch", 6.0),
               Load("BMS, sensors, nav, pumps", 4.0)],
        converter_eff=0.94, overhead_w=1.5)


def product_oc_node() -> ModuleSpec:
    return ModuleSpec(
        name="TideCore Node", phase="Phase 3 · Bluewater — product: floating compute raft",
        solar=SolarSpec(3000, 5.0, "MPPT"),
        battery=BatterySpec(51.2, 600, "LFP"),
        loads=[Load("4x Jetson AGX Orin (avg 40 W each)", 160.0),
               Load("Network (fibre/5G backhaul, switch)", 15.0),
               Load("Thermal pumps, BMS, sensors, nav", 20.0)],
        converter_eff=0.95, overhead_w=5.0)


ALL_MODULES = [phase0_bench_kit, phase0_duty_cycled, phase1_tank_prototype,
               phase2_buoy_pilot, product_oc_edge, product_oc_node]


def all_summaries() -> list[dict]:
    return [f().summary() for f in ALL_MODULES]


def simulate_days(m: ModuleSpec, days: int = 7, cloudy: list[float] | None = None,
                  start_soc: float = 0.9, step_h: float = 0.25) -> list[tuple[float, float]]:
    """Hour-by-hour battery energy simulation. Returns [(hour, soc_fraction)]."""
    import math
    cloudy = cloudy or [1.0] * days
    cap = m.battery.energy_wh
    floor = cap * (1 - m.battery.usable_frac)
    e = cap * start_soc
    out = []
    peak = m.solar.panel_w * m.solar.controller_eff * m.solar.derate
    # sine day 06:00-18:00 whose integral equals peak_sun_hours * peak
    amp = peak * m.solar.peak_sun_hours * math.pi / 24
    load_w = m.load_w_at_battery()
    on_hours = m.loads[0].hours_per_day if m.loads else 24
    t = 0.0
    while t < days * 24:
        d, h = int(t // 24), t % 24
        pv = max(0.0, amp * math.sin(math.pi * (h - 6) / 12)) * cloudy[min(d, len(cloudy) - 1)]
        # duty-cycled loads run centred on solar noon
        running = on_hours >= 24 or abs(h - 12) <= on_hours / 2
        load = (load_w if running else m.overhead_w) if e > floor else m.overhead_w
        e += (pv * m.battery.charge_eff - load) * step_h
        e = min(cap, max(0.0, e))
        out.append((t, e / cap))
        t += step_h
    return out
