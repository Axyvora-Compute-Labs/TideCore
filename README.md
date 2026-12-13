# Axyvora TideCore

**Solar-powered compute, cooled by the sea.** Open hardware, software and test procedures for
TideCore, the ocean compute module from [Axyvora Compute Labs](https://www.axyvoracomputelabs.com/).

[![CI](https://github.com/Axyvora-Compute-Labs/TideCore/actions/workflows/ci.yml/badge.svg)](https://github.com/Axyvora-Compute-Labs/TideCore/actions/workflows/ci.yml)
![Software: Apache-2.0](https://img.shields.io/badge/software-Apache--2.0-blue)
![Hardware: CERN-OHL-P-2.0](https://img.shields.io/badge/hardware-CERN--OHL--P--2.0-green)
![Docs: CC BY 4.0](https://img.shields.io/badge/docs-CC%20BY%204.0-lightgrey)

A floating surface unit harvests and stores solar energy. A sealed compute pod below it uses the
water as its heat sink. One hybrid tether carries DC power and Ethernet between them. The
project grows in four phases, from a 20 W bench kit to a 3 kW compute raft, and each phase must
pass a written exit gate before the next one starts.

![TC-SCH-001 Shoreline power path](hardware/schematics/TC-SCH-001_shoreline_power_path.png)

## Phases

| Phase | Name | Proves | PV | Storage | Compute | Energy margin |
|---|---|---|---|---|---|---|
| 0 | **Shoreline** | Measurement, power-aware scheduling, telemetry on the bench | 20 W | 12 V 7 Ah SLA | Raspberry Pi 4/5 | 0.35 at 24 h, 1.32 duty-cycled |
| 1 | **Harbor** | Sealed pod in a tank and at a dock | 100 W | 12.8 V 50 Ah LiFePO4 | Jetson Orin Nano | 1.52 |
| 2 | **Coastal** | 30-day moored pilot at 24 V with an LTE uplink | 400 W | 25.6 V 200 Ah LiFePO4 | Jetson Orin NX | 2.08 |
| 3 | **Bluewater** | Products: TideCore Edge and TideCore Node | 0.6 / 3.0 kWp | 7.7 / 30.7 kWh | 2 × Orin NX / 4 × AGX Orin | 1.96 / 2.30 |

Energy margin is stored solar energy divided by daily demand, from the open
[energy model](docs/energy-model.md). Above 1.0 the sun covers the load; the target is 1.3.

## What is in this repository

```
TideCore/
├── hardware/                  CERN-OHL-P-2.0
│   ├── schematics/            9 drawings, each as PDF, SVG and PNG
│   ├── bom/                   bills of materials (CSV), one per phase plus board and tools
│   ├── wiring/                harness tables (CSV), one per phase
│   └── src/                   Python sources that generate the drawings
├── software/                  Apache-2.0: node agent, scheduler, drivers, energy model, tests
├── schemas/                   telemetry JSON Schema
├── tools/                     check_hardware.py: register, BOM and wiring consistency
└── docs/                      CC BY 4.0: architecture, phase procedures, energy model, safety
```

### Drawings

| Drawing | Title | Phase |
|---|---|---|
| [TC-SCH-001](hardware/schematics/TC-SCH-001_shoreline_power_path.pdf) | Power path | Shoreline |
| [TC-SCH-002](hardware/schematics/TC-SCH-002_shoreline_measurement_network.pdf) | Measurement and network | Shoreline |
| [TC-SCH-101](hardware/schematics/TC-SCH-101_harbor_surface_power.pdf) | Surface power box | Harbor |
| [TC-SCH-102](hardware/schematics/TC-SCH-102_harbor_pod_power.pdf) | Pod power train | Harbor |
| [TC-SCH-103](hardware/schematics/TC-SCH-103_harbor_pod_supervisor.pdf) | Pod supervisor and sensors | Harbor |
| [TC-SCH-201](hardware/schematics/TC-SCH-201_coastal_buoy_power.pdf) | Buoy power system | Coastal |
| [TC-SCH-202](hardware/schematics/TC-SCH-202_coastal_comms_tether_pod.pdf) | Comms, tether and pod | Coastal |
| [TC-SCH-301](hardware/schematics/TC-SCH-301_bluewater_node_reference.pdf) | TideCore Node reference (single-line) | Bluewater |
| [TC-SCH-901](hardware/schematics/TC-SCH-901_tc-pwr-01_board.pdf) | TC-PWR-01 power and monitor board | Shoreline upgrade |

BOMs, wiring tables and conventions are in the [drawing register](hardware/README.md).

## Quick start: Phase 0 (Shoreline)

1. Buy the parts in [TC-BOM-000](hardware/bom/TC-BOM-000_shoreline.csv): 20 W panel, 12 V 10 A
   charge controller, 12 V 7 Ah SLA battery, 12 → 5 V 3 A buck converter, INA219 module, 5-port
   switch, 5 A fuse and holder, wire, jumpers and a multimeter.
2. Read [safety.md](docs/safety.md), then wire to [TC-SCH-001](hardware/schematics/TC-SCH-001_shoreline_power_path.pdf)
   and [TC-SCH-002](hardware/schematics/TC-SCH-002_shoreline_measurement_network.pdf) in the
   order given in [phase0-shoreline.md](docs/phase0-shoreline.md).
3. On the Raspberry Pi:

   ```bash
   sudo raspi-config nonint do_i2c 0
   git clone https://github.com/Axyvora-Compute-Labs/TideCore.git && cd TideCore/software
   pip install ".[hw]" --break-system-packages
   tidecore-node --csv logs/power.csv
   ```

4. From a laptop on the switch: `curl http://<pi-address>:8080/telemetry`.
5. Run experiments E1 to E7 and record the results.

No hardware yet? `pip install ./software && tidecore-node --simulate`.

## Development

```bash
pip install "./software[dev]" -r hardware/requirements.txt
python -m pytest -q software/tests          # software tests
python hardware/src/build_all.py            # rebuild every drawing
python tools/check_hardware.py              # register, BOM and wiring consistency
```

CI runs all three on every push and pull request. See [CONTRIBUTING.md](CONTRIBUTING.md).

## Open core

Everything in this repository is open. The following are proprietary to Axyvora Compute Labs and
are not part of it: the pod pressure hull and frame, hull and mooring designs, the fleet
orchestrator (`tidecore_fleet`), the seawater thermal model (`tidecore_thermal`) and the cloud
services. They connect to the open software only through
[`software/tidecore/interfaces.py`](software/tidecore/interfaces.py), and the open stack runs
without them. See [architecture.md](docs/architecture.md#open-core).

## Licences

| Material | Licence |
|---|---|
| Software (`software/`, `tools/`, `schemas/`, `.github/`) | [Apache-2.0](LICENSES/Apache-2.0.txt) |
| Hardware (`hardware/`) | [CERN-OHL-P-2.0](LICENSES/CERN-OHL-P-2.0.txt) |
| Documentation (`docs/`, README files) | [CC BY 4.0](LICENSES/CC-BY-4.0.txt) |

"Axyvora", "Axyvora Compute Labs" and "TideCore" are trademarks of Axyvora Compute Labs.
See [LICENSE](LICENSE) and [NOTICE](NOTICE).

## Safety

These are reference designs for people competent in DC electrical work and marine operations.
Batteries, PV arrays and work on water can injure or kill. Read [docs/safety.md](docs/safety.md),
follow local regulations, and get the permissions a deployment needs. There is no warranty.

## Contact

- Bugs and design questions: GitHub issues.
- Security or safety problems: see [SECURITY.md](SECURITY.md).
- Partnerships: [axyvoracomputelabs.com](https://www.axyvoracomputelabs.com/).

If you use TideCore in research, please cite it using [CITATION.cff](CITATION.cff).
