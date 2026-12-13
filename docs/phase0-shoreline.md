# Phase 0 · Shoreline: bench kit

**Goal.** Prove the measurement chain, the power-aware scheduler and the telemetry path on a
bench, with real sun, before anything goes near water.

| Item | Reference |
|---|---|
| Drawings | [TC-SCH-001 power path](../hardware/schematics/TC-SCH-001_shoreline_power_path.pdf), [TC-SCH-002 measurement and network](../hardware/schematics/TC-SCH-002_shoreline_measurement_network.pdf) |
| Parts | [TC-BOM-000](../hardware/bom/TC-BOM-000_shoreline.csv), tools in [TC-BOM-990](../hardware/bom/TC-BOM-990_tools_consumables.csv) |
| Wiring | [TC-WIR-000](../hardware/wiring/TC-WIR-000_shoreline.csv) |
| Upgrade | [TC-SCH-901 TC-PWR-01 board](../hardware/schematics/TC-SCH-901_tc-pwr-01_board.pdf) replaces the loose fuse holder and INA219 breakout |

![TC-SCH-001](../hardware/schematics/TC-SCH-001_shoreline_power_path.png)

## What the model predicts

From [energy-model.md](energy-model.md), with 5 peak sun hours and a PWM controller:

| Quantity | Value |
|---|---|
| Harvest | 63.8 Wh/day (54.2 Wh/day stored) |
| Load at the battery, Pi 4 + switch | 6.4 W, 153.6 Wh/day if run 24 h |
| Energy margin, 24 h operation | **0.35** (not sustainable) |
| Battery autonomy at full load | 6.6 h |
| Sustainable duty cycle | about 6 h/day at full load (margin 1.32) |

The bench kit cannot run 24 hours a day on a 20 W panel, and that is the point: Phase 0 tests
the scheduler that decides what runs when energy is short.

## Before you start

- Read [safety.md](safety.md). The SLA battery can deliver hundreds of amps into a short.
- Set the charge controller's battery type to **SEALED / AGM** before connecting anything else.
- Keep F1 out of its holder until the battery wiring is complete.

## Assembly order

Connect in this order and disconnect in the reverse order. Wire IDs refer to TC-WIR-000.

1. Battery to controller: W3 (BAT+, through the fuse holder FH1, F1 removed) and W4 (BAT−).
2. Fit F1. The controller powers up and shows the battery voltage.
3. Panel to controller: W1 and W2 through J1. Cover the panel while connecting it.
4. Set U3 to 5.1 V with a dummy load, before the Raspberry Pi is connected.
5. Load side: W5 (controller LOAD+ to U2 VIN+), W12 (U2 VIN− to U3 IN+), W6 (LOAD− to U3 IN−).
   U2 must sit in the positive feed so that it measures everything the load draws.
6. U3 output to U4 (W7) and SW1 (W8).
7. I²C: W11 from U2 to the Raspberry Pi header: VCC to pin 1 (3V3), GND to pin 6, SCL to pin 5,
   SDA to pin 3. Never power the INA219 logic from 5 V.
8. Ethernet: W10 (U4 to SW1) and W9 (laptop to SW1).

## Commissioning checks

| Check | Where | Expected |
|---|---|---|
| Battery, rested | TP1 to TP5 | 12.6–12.9 V when full |
| Load output | TP2 to TP5 | equal to the battery voltage while the controller's load output is on |
| Measured rail | TP3 to TP5 | TP2 minus I × 0.1 Ω (about 0.1 V at 1 A) |
| Compute rail | TP4 to TP5 | 5.05–5.15 V with the Raspberry Pi running |
| I²C | `i2cdetect -y 1` | device at 0x40 |

## Software

```bash
sudo raspi-config nonint do_i2c 0
sudo apt install -y i2c-tools python3-pip
git clone <this repository> ~/TideCore && cd ~/TideCore/software
pip install ".[hw]" --break-system-packages
python3 -m tidecore.node --csv logs/power.csv      # dry run: logs mode changes, runs nothing
python3 -m tidecore.node --live                    # starts and stops the configured jobs
```

From the laptop: `curl http://<pi-address>:8080/telemetry`. To start the agent at boot, install
[`software/systemd/tidecore-node.service`](../software/systemd/tidecore-node.service).

## Experiments

Record every result in a dated log. Each experiment states the pass criterion up front.

| ID | Experiment | Method | Pass |
|---|---|---|---|
| E1 | Sensor accuracy | Compare INA219 bus voltage and current with the multimeter at three loads (idle, Pi busy, Pi + switch busy) | Within 2 % on voltage and 20 mA on current |
| E2 | Load profile | Log 1 h idle and 1 h under a CPU stress job | Average at the battery within ±20 % of the model's 6.4 W; update the model if not |
| E3 | Solar harvest | Log a full clear day with the panel at the site's best fixed tilt | Harvest within ±25 % of 63.8 Wh at the day's measured sun hours |
| E4 | Battery autonomy | Panel covered, full battery, full load, stop at 50 % state of charge (about 12.06 V rested) | Time to 50 % within ±20 % of the model (6.6 h) |
| E5 | Scheduler modes | Run the agent with `--simulate` and then on the real battery through the thresholds | Every FULL, ECO, SURVIVAL and SHUTDOWN transition logged once, no oscillation inside the 3 % hysteresis band |
| E6 | Duty cycle | Three days on solar with the duty cycle from the model (about 6 h/day of full load around noon) | Rested state of charge after day 3 within 10 % of day 1 |
| E7 | Telemetry | Poll `/telemetry` from the laptop every 10 s for 24 h | At least 99 % of polls answered; CSV log has no gaps over 30 s |

## Exit gate to Phase 1

- E1 to E7 passed and logged.
- Model inputs updated from measurement: peak sun hours, derating, load watts.
- Scheduler thresholds chosen for LiFePO4 for Harbor and written into the configuration.
- A short written decision, reviewed by the team, to start Phase 1.
