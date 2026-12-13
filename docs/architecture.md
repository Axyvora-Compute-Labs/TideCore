# Architecture

TideCore is a solar-powered compute module that runs next to, and later in, the sea. A floating
surface unit collects and stores solar energy; a sealed compute pod below it uses the water as its
heat sink. One hybrid tether carries DC power and Ethernet between them.

```mermaid
flowchart LR
  PV[PV array] --> MPPT[Charge controller]
  MPPT --> BAT[(LiFePO4 bank<br/>+ shunt monitor)]
  MPPT -- load output, LVD --> FEED[Pod feed<br/>fuse + breaker]
  BAT --- MPPT
  FEED == hybrid tether<br/>power + Ethernet ==> POD
  subgraph POD[Sealed compute pod]
    PROT[Input protection<br/>+ INA226] --> SWITCH[Switched compute rail]
    SWITCH --> DCDC[DC-DC] --> JETSON[Jetson compute]
    PROT --> SUP[Supervisor MCU<br/>leak · temperature · watchdog]
    SUP -- JETSON_EN --> SWITCH
    SUP <-- UART --> JETSON
  end
  GW[Surface gateway<br/>node agent] <-- Ethernet --> JETSON
  GW <-- VE.Direct / I2C --> MPPT
  GW --> UPLINK[LTE / 5G / fibre] --> CLOUD[Fleet orchestrator<br/>proprietary]
```

## Phases

| Phase | Name | What it proves | PV | Storage | Compute | Drawings | BOM |
|---|---|---|---|---|---|---|---|
| 0 | Shoreline | Measurement, power-aware scheduling, telemetry on the bench | 20 W | 12 V 7 Ah SLA (84 Wh) | Raspberry Pi 4/5 | TC-SCH-001, 002, 901 | TC-BOM-000, 901 |
| 1 | Harbor | Sealed pod, leak and thermal behaviour in a tank and at a dock | 100 W | 12.8 V 50 Ah LiFePO4 (640 Wh) | Jetson Orin Nano | TC-SCH-101 to 103 | TC-BOM-100 |
| 2 | Coastal | 30-day moored pilot at 24 V with a cellular uplink | 400 W | 25.6 V 200 Ah LiFePO4 (5.1 kWh) | Jetson Orin NX | TC-SCH-201, 202 | TC-BOM-200 |
| 3 | Bluewater | Products: TideCore Edge (24 V) and TideCore Node (48 V) | 0.6 / 3.0 kWp | 7.7 / 30.7 kWh | 2 × Orin NX / 4 × AGX Orin | TC-SCH-301 | TC-BOM-300 |

Each phase has an exit gate (see the phase documents). A phase starts only when the previous
gate is passed, so field risk grows only as the measured data supports it.

## Electrical design rules

These apply to every phase and are enforced on the drawings:

1. **Fuse at the source.** Every conductor is protected at the end that can supply fault
   current: the battery fuse sits on or within 150 mm of the battery positive.
2. **One 0 V reference.** The battery negative carries a shunt. Only the battery lands on the
   battery side of the shunt; every other return lands on the load side, so the monitor sees all
   current.
3. **The charge controller's low-voltage disconnect (LVD) is the last line of defence.** Loads
   that matter are fed from the controller's load output. Software shuts down first; the LVD
   cuts power if software fails.
4. **The pod protects itself.** Reverse polarity, transient clamp, a fuse at the penetrator,
   and a compute rail that stays off until the supervisor allows it.
5. **The supervisor never depends on the computer it supervises.** It has its own always-on
   supply, a hardware watchdog, and the authority to cut the compute rail.

## Software

The node agent (`software/tidecore/node.py`) runs on the gateway or the compute module:

```
INA219 / INA226 ──► SoC estimator ──► power scheduler ──► systemd jobs
      │                 (coulomb count +     (FULL / ECO /        start / stop
      │                  rest-voltage          SURVIVAL /
      ▼                  correction)           SHUTDOWN)
  CSV log  ◄──────────── telemetry ─────────► GET /telemetry (JSON)
                             │
                             └─► fleet plug-in (proprietary, optional)
```

- Sampling, state of charge, the scheduler and telemetry are open source (Apache-2.0).
- The telemetry format is fixed by [`schemas/telemetry.schema.json`](../schemas/telemetry.schema.json);
  see [telemetry.md](telemetry.md).
- The energy model (`software/tidecore/energy_model.py`) sizes every phase and product; see
  [energy-model.md](energy-model.md).

## Open core

| Open (this repository) | Proprietary (Axyvora Compute Labs) |
|---|---|
| All schematics, BOMs and wiring tables | Pod pressure hull, penetrator layout and frame |
| TC-PWR-01 power and monitor board | Mooring, hull and anti-fouling designs |
| Node agent, scheduler, drivers, energy model | `tidecore_fleet`: workload placement from energy forecasts |
| Telemetry schema | `tidecore_thermal`: seawater heat-exchanger model and compute derating |
| Test procedures and exit gates | Cloud dashboard, OTA updates, customer provisioning |

Proprietary modules plug in through two interfaces in
[`software/tidecore/interfaces.py`](../software/tidecore/interfaces.py):

| Interface | Methods | Open fallback |
|---|---|---|
| `FleetOrchestrator` | `report(node_id, telemetry)`, `assignments(node_id)` | `LocalOnlyOrchestrator`: runs the local job list |
| `ThermalModel` | `max_compute_w(water_c, pod_c)` | `SimpleThermal`: no limit below 45 °C pod air, linear derating to zero at 60 °C |

`load_plugin(module, cls, fallback)` imports the proprietary package when it is installed and
falls back to the open implementation otherwise, so the open stack always runs on its own.
