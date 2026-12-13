# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Axyvora Compute Labs
"""Minimal INA219 driver (no Adafruit dependency) + simulator.

Wiring (Phase 0): INA219 VIN+ / VIN- in series with the +12 V LOAD line
(charge-controller LOAD+ -> fuse -> VIN+ ; VIN- -> buck converter IN+).
I2C: VCC->3V3, GND->GND, SDA->GPIO2 (pin 3), SCL->GPIO3 (pin 5) on a Raspberry Pi.

Module shunt is 0.1 ohm -> +/-3.2 A range with PGA /8, bus range 32 V.
"""
from __future__ import annotations

import math
import random
import time
from dataclasses import dataclass

REG_CONFIG = 0x00
REG_SHUNT = 0x01
REG_BUS = 0x02
REG_POWER = 0x03
REG_CURRENT = 0x04
REG_CAL = 0x05

# 32 V bus range, PGA /8 (320 mV), 12-bit 128-sample averaging, continuous
CONFIG_32V_3A2 = 0x3FFF


@dataclass
class Reading:
    t: float          # unix time
    bus_v: float      # volts at VIN- (load side)
    shunt_mv: float   # millivolts across shunt
    current_a: float  # amps (positive = into load)
    power_w: float

    @property
    def supply_v(self) -> float:
        return self.bus_v + self.shunt_mv / 1000.0


class INA219:
    def __init__(self, bus: int = 1, address: int = 0x40,
                 shunt_ohm: float = 0.1, max_current_a: float = 3.2):
        from smbus2 import SMBus  # imported lazily so simulator works anywhere
        self._bus = SMBus(bus)
        self.addr = address
        self.shunt_ohm = shunt_ohm
        # current_LSB rounded up to a clean value
        self.current_lsb = math.ceil(max_current_a / 32768 * 1e6) / 1e6
        self.power_lsb = 20 * self.current_lsb
        self.cal = int(0.04096 / (self.current_lsb * shunt_ohm))
        self._write(REG_CONFIG, CONFIG_32V_3A2)
        self._write(REG_CAL, self.cal)

    def _write(self, reg: int, value: int) -> None:
        self._bus.write_i2c_block_data(self.addr, reg, [(value >> 8) & 0xFF, value & 0xFF])

    def _read(self, reg: int, signed: bool = False) -> int:
        hi, lo = self._bus.read_i2c_block_data(self.addr, reg, 2)
        v = (hi << 8) | lo
        if signed and v & 0x8000:
            v -= 1 << 16
        return v

    def read(self) -> Reading:
        # re-write calibration: a brown-out resets the chip
        self._write(REG_CAL, self.cal)
        bus_raw = self._read(REG_BUS)
        bus_v = (bus_raw >> 3) * 0.004
        shunt_mv = self._read(REG_SHUNT, signed=True) * 0.01
        current = self._read(REG_CURRENT, signed=True) * self.current_lsb
        power = self._read(REG_POWER) * self.power_lsb
        return Reading(time.time(), bus_v, shunt_mv, current, power)


class SimulatedINA219:
    """Bench-free stand-in: a 12 V SLA feeding a ~6 W load with solar bump."""

    def __init__(self, load_w: float = 6.2, seed: int = 0):
        self.load_w = load_w
        self.rng = random.Random(seed)

    def read(self) -> Reading:
        hour = (time.localtime().tm_hour + time.localtime().tm_min / 60)
        sun = max(0.0, math.sin(math.pi * (hour - 6) / 12))
        v = 12.2 + 1.2 * sun + self.rng.gauss(0, 0.02)
        p = self.load_w * (1 + self.rng.gauss(0, 0.05))
        i = p / v
        return Reading(time.time(), v - i * 0.1, i * 100.0, i, p)


def open_sensor(simulate: bool = False, **kw):
    if simulate:
        return SimulatedINA219()
    try:
        return INA219(**kw)
    except Exception as exc:  # no I2C / smbus2 missing
        print(f"[ina219] hardware unavailable ({exc}); using simulator")
        return SimulatedINA219()
