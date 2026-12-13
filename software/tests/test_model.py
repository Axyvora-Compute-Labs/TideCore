# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Axyvora Compute Labs
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tidecore.battery import SocEstimator, soc_from_ocv
from tidecore.energy_model import (phase0_bench_kit, phase0_duty_cycled,
                                        phase1_tank_prototype, phase2_buoy_pilot,
                                        product_oc_edge, product_oc_node)
from tidecore.scheduler import Mode, PowerScheduler, default_jobs


def test_phase0_cannot_run_24h():
    m = phase0_bench_kit()
    assert m.energy_margin() < 1.0          # 20 W panel can't carry ~6 W 24/7
    assert 5 < m.autonomy_h() < 9


def test_duty_cycle_is_sustainable():
    assert phase0_duty_cycled().energy_margin() >= 1.25


def test_later_phases_have_margin():
    for f in (phase1_tank_prototype, phase2_buoy_pilot, product_oc_edge, product_oc_node):
        assert f().energy_margin() >= 1.3, f().name
        assert f().autonomy_h() >= 24, f().name


def test_ocv():
    assert soc_from_ocv(12.7) == 100
    assert 45 < soc_from_ocv(12.06) <= 50.1
    assert soc_from_ocv(10.0) == 0


def test_coulomb_counting():
    e = SocEstimator(capacity_ah=7, soc=100)
    e.update(0.5, 12.3, 3600)   # 0.5 Ah out of 7 Ah
    assert abs(e.soc - (100 - 0.5 / 7 * 100)) < 1e-6


def test_scheduler_modes():
    s = PowerScheduler(jobs=default_jobs())
    assert s.decide(90, 12.8) == Mode.FULL
    s.apply(Mode.FULL)
    assert s.decide(60, 12.3) == Mode.ECO
    acts = s.apply(Mode.ECO)
    assert any("stop batch" in a for a in acts)
    assert s.decide(45, 12.0) == Mode.SURVIVAL
    s.apply(Mode.SURVIVAL)
    assert s.decide(40, 11.6) == Mode.SHUTDOWN
