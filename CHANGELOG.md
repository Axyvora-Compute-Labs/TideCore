# Changelog

All notable changes to this project are recorded here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and versions follow
[Semantic Versioning](https://semver.org/). Drawing revisions are listed by drawing number.

## [Unreleased]

## [0.1.0] - 2026-12-13

First public release.

### Hardware (CERN-OHL-P-2.0)

- Drawings, all revision A:
  - TC-SCH-001 Shoreline power path, TC-SCH-002 Shoreline measurement and network
  - TC-SCH-101 Harbor surface power box, TC-SCH-102 pod power train, TC-SCH-103 pod supervisor
    and sensors
  - TC-SCH-201 Coastal buoy power system, TC-SCH-202 comms, tether and 24 V pod variant
  - TC-SCH-301 TideCore Node reference architecture (single-line)
  - TC-SCH-901 TC-PWR-01 power and monitor board
- Bills of materials TC-BOM-000, 100, 200, 300, 901 and 990 (tools and consumables).
- Wiring tables TC-WIR-000, 100 and 200.
- Drawing generator (`hardware/src/`) with reproducible SVG and PDF output.

### Software (Apache-2.0)

- Node agent with INA219 driver and simulator, state-of-charge estimator, power-aware scheduler,
  CSV logging and JSON telemetry over HTTP.
- Energy and resource model for every phase and product, with a 7-day simulation.
- Plug-in interfaces for the proprietary fleet and thermal modules.
- Telemetry JSON Schema and tests that check the agent against it.

### Documentation (CC BY 4.0)

- Architecture, phase procedures with experiments and exit gates (Shoreline, Harbor, Coastal,
  Bluewater), energy model, telemetry and safety.

### Tooling

- `tools/check_hardware.py` for drawing register, BOM and wiring consistency.
- CI: software tests on Python 3.10–3.13, drawing build and hardware checks.

[Unreleased]: https://github.com/Axyvora-Compute-Labs/TideCore/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/Axyvora-Compute-Labs/TideCore/releases/tag/v0.1.0
