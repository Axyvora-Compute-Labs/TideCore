# TideCore software

Open-core software for Axyvora TideCore: the node agent, power-aware scheduler, sensor drivers
and the energy model. Licensed under Apache-2.0.

Runs on the compute module or gateway: a Raspberry Pi 4/5 in Phase 0 (Shoreline), a Jetson Orin
from Phase 1 (Harbor) onward. Python 3.10 or later, no required dependencies.

| Path | What it does |
|---|---|
| `tidecore/ina219.py` | INA219 register driver (no vendor library) and a simulator |
| `tidecore/battery.py` | State of charge: coulomb counting with rest-voltage correction (SLA and LiFePO4) |
| `tidecore/scheduler.py` | Power-aware modes FULL / ECO / SURVIVAL / SHUTDOWN that start and stop systemd jobs |
| `tidecore/node.py` | Node agent: sample, estimate, schedule, CSV log, JSON telemetry on `:8080` |
| `tidecore/energy_model.py` | Energy and resource model for every phase and product |
| `tidecore/interfaces.py` | Plug-in boundary for proprietary modules (fleet, thermal) |
| `tools/resource_model.py` | Sizing table, CSV export and a 7-day simulation plot |
| `systemd/tidecore-node.service` | Starts the agent at boot |
| `tests/` | Model, battery, scheduler and telemetry tests |

## Install

```bash
cd software
pip install ".[hw]"                 # on the node (adds smbus2 for I²C)
pip install ".[dev]"                # for development (pytest, jsonschema)
```

On Raspberry Pi OS add `--break-system-packages`, or use a virtual environment.

## Run

```bash
tidecore-node --simulate                       # no hardware needed
tidecore-node --csv logs/power.csv             # real sensor, dry run: logs mode changes only
tidecore-node --live                           # real sensor, starts and stops jobs
curl http://<node-address>:8080/telemetry      # from a laptop on the same switch
```

Options: `--interval` (s), `--port`, `--capacity-ah`, `--start-soc`, `--chem SLA|LFP`,
`--max-samples`. The telemetry format is documented in [`../docs/telemetry.md`](../docs/telemetry.md)
and fixed by [`../schemas/telemetry.schema.json`](../schemas/telemetry.schema.json).

The default jobs in `scheduler.default_jobs()` are examples (`inference`, `batch` systemd units);
replace them with your own services.

## Energy model

```bash
python3 tools/resource_model.py
python3 tools/resource_model.py --csv model.csv --plot sim.png    # needs matplotlib
```

See [`../docs/energy-model.md`](../docs/energy-model.md) for the method and assumptions.

## Proprietary plug-ins

`node.py` loads `tidecore_fleet.Orchestrator` if that package is installed and otherwise uses the
open `LocalOnlyOrchestrator`. The thermal model works the same way with `ThermalModel`. The open
stack is complete without them; see [`../docs/architecture.md`](../docs/architecture.md#open-core).

## Tests

```bash
python3 -m pytest -q
```
