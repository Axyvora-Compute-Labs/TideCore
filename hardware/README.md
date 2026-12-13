# TideCore hardware

Drawings, bills of materials and wiring tables for every phase of Axyvora TideCore.
Everything in this folder is open hardware under the CERN Open Hardware Licence v2, Permissive
(`CERN-OHL-P-2.0`). The full text is in [`../LICENSES/CERN-OHL-P-2.0.txt`](../LICENSES/CERN-OHL-P-2.0.txt).

The drawings are generated from Python sources in [`src/`](src/), so every change is reviewable
as a diff. PDF is the reference format; SVG and PNG are provided for viewing on the web.

## Drawing register

| Drawing | Title | Phase | Sheet | Status | Files |
|---|---|---|---|---|---|
| TC-SCH-001 | Power path | Shoreline (0) | 1 of 2 | Released for prototype | [PDF](schematics/TC-SCH-001_shoreline_power_path.pdf) · [SVG](schematics/TC-SCH-001_shoreline_power_path.svg) · [PNG](schematics/TC-SCH-001_shoreline_power_path.png) |
| TC-SCH-002 | Measurement and network | Shoreline (0) | 2 of 2 | Released for prototype | [PDF](schematics/TC-SCH-002_shoreline_measurement_network.pdf) · [SVG](schematics/TC-SCH-002_shoreline_measurement_network.svg) · [PNG](schematics/TC-SCH-002_shoreline_measurement_network.png) |
| TC-SCH-101 | Surface power box | Harbor (1) | 1 of 3 | Released for prototype | [PDF](schematics/TC-SCH-101_harbor_surface_power.pdf) · [SVG](schematics/TC-SCH-101_harbor_surface_power.svg) · [PNG](schematics/TC-SCH-101_harbor_surface_power.png) |
| TC-SCH-102 | Pod power train | Harbor (1) | 2 of 3 | Released for prototype | [PDF](schematics/TC-SCH-102_harbor_pod_power.pdf) · [SVG](schematics/TC-SCH-102_harbor_pod_power.svg) · [PNG](schematics/TC-SCH-102_harbor_pod_power.png) |
| TC-SCH-103 | Pod supervisor and sensors | Harbor (1) | 3 of 3 | Released for prototype | [PDF](schematics/TC-SCH-103_harbor_pod_supervisor.pdf) · [SVG](schematics/TC-SCH-103_harbor_pod_supervisor.svg) · [PNG](schematics/TC-SCH-103_harbor_pod_supervisor.png) |
| TC-SCH-201 | Buoy power system | Coastal (2) | 1 of 2 | Released for prototype | [PDF](schematics/TC-SCH-201_coastal_buoy_power.pdf) · [SVG](schematics/TC-SCH-201_coastal_buoy_power.svg) · [PNG](schematics/TC-SCH-201_coastal_buoy_power.png) |
| TC-SCH-202 | Comms, tether and pod | Coastal (2) | 2 of 2 | Released for prototype | [PDF](schematics/TC-SCH-202_coastal_comms_tether_pod.pdf) · [SVG](schematics/TC-SCH-202_coastal_comms_tether_pod.svg) · [PNG](schematics/TC-SCH-202_coastal_comms_tether_pod.png) |
| TC-SCH-301 | TideCore Node reference (single-line) | Bluewater (3) | 1 of 1 | Reference design | [PDF](schematics/TC-SCH-301_bluewater_node_reference.pdf) · [SVG](schematics/TC-SCH-301_bluewater_node_reference.svg) · [PNG](schematics/TC-SCH-301_bluewater_node_reference.png) |
| TC-SCH-901 | TC-PWR-01 power and monitor board | Shoreline (0) upgrade | 1 of 1 | Released for prototype | [PDF](schematics/TC-SCH-901_tc-pwr-01_board.pdf) · [SVG](schematics/TC-SCH-901_tc-pwr-01_board.svg) · [PNG](schematics/TC-SCH-901_tc-pwr-01_board.png) |

## Bills of materials

| Document | Scope | File |
|---|---|---|
| TC-BOM-000 | Shoreline bench kit (Phase 0) | [CSV](bom/TC-BOM-000_shoreline.csv) |
| TC-BOM-100 | Harbor surface box and sealed pod (Phase 1) | [CSV](bom/TC-BOM-100_harbor.csv) |
| TC-BOM-200 | Coastal buoy, comms and 24 V pod variant (Phase 2) | [CSV](bom/TC-BOM-200_coastal.csv) |
| TC-BOM-300 | TideCore Node reference (Phase 3) | [CSV](bom/TC-BOM-300_bluewater_reference.csv) |
| TC-BOM-901 | TC-PWR-01 power and monitor board | [CSV](bom/TC-BOM-901_tc-pwr-01.csv) |
| TC-BOM-990 | Tools and consumables | [CSV](bom/TC-BOM-990_tools_consumables.csv) |

Columns: `assembly, refdes, qty, unit, description, spec, example_part, notes, unit_cost_inr`.
`example_part` names a part that meets the spec; any equivalent is fine. `unit_cost_inr` is left
blank on purpose: prices change by supplier and week, so fill it from your own quotes.

## Wiring tables

| Document | Scope | File |
|---|---|---|
| TC-WIR-000 | Shoreline bench kit | [CSV](wiring/TC-WIR-000_shoreline.csv) |
| TC-WIR-100 | Harbor surface box, tether and pod | [CSV](wiring/TC-WIR-100_harbor.csv) |
| TC-WIR-200 | Coastal buoy, comms and tether | [CSV](wiring/TC-WIR-200_coastal.csv) |

Columns: `wire_id, from_ref, from_pin, to_ref, to_pin, net, conductor_mm2, colour, max_current_A,
protection, length_m, notes`. The drawings label the main power and harness runs; the wiring
table is the master list and also covers short links inside enclosures.

## Conventions

- **Drawing numbers.** `TC-SCH-0xx` Shoreline, `1xx` Harbor, `2xx` Coastal, `3xx` Bluewater,
  `9xx` circuit boards. BOMs (`TC-BOM-`) and wiring tables (`TC-WIR-`) use the same series.
- **Net colours.** Orange PV, red battery and DC bus, magenta regulated rails, grey 0 V return,
  blue signal and control, teal Ethernet. Grey dashed blocks are proprietary.
- **Connections.** A dot marks a junction; crossing lines without a dot are not connected. The
  same net label on one sheet is the same net. A flag with a drawing number continues on that
  sheet.
- **Reference designators** are unique within an assembly (`bench`, `surface`, `pod`, `buoy`,
  `node`, `pwr01`): BT battery, C capacitor, CB breaker, D diode, F fuse, J connector, LK leak
  probe or link, NL navigation light, PV module, Q transistor or isolator, R resistor or shunt,
  S switch, SPD surge protector, SW network switch or eFuse, TP test point, U module or IC,
  W wire or cable.
- **Revisions.** Each sheet carries a revision letter in its title block. A change to a released
  sheet raises the letter and gets a line in [`../CHANGELOG.md`](../CHANGELOG.md).

## Building the drawings

```bash
pip install -r hardware/requirements.txt
sudo apt install fonts-inter            # the title blocks use Inter; any sans font works
python hardware/src/build_all.py        # all sheets, or name some: build_all.py TC-SCH-102
python tools/check_hardware.py          # register, BOM and wiring consistency
```

| Source | Purpose |
|---|---|
| [`src/tcdraw.py`](src/tcdraw.py) | Sheet frame, title block, notes, net colours, block and label helpers |
| [`src/circuits.py`](src/circuits.py) | Reusable sub-circuits: input protection, high-side switch, leak input, I²C bus |
| [`src/sch_shoreline.py`](src/sch_shoreline.py) | TC-SCH-001, TC-SCH-002 |
| [`src/sch_harbor.py`](src/sch_harbor.py) | TC-SCH-101 to TC-SCH-103 |
| [`src/sch_coastal.py`](src/sch_coastal.py) | TC-SCH-201, TC-SCH-202 |
| [`src/sch_bluewater.py`](src/sch_bluewater.py) | TC-SCH-301 |
| [`src/sch_pwr01.py`](src/sch_pwr01.py) | TC-SCH-901 |
| [`src/build_all.py`](src/build_all.py) | Builds every sheet |

Output is reproducible: rebuilding unchanged sources gives byte-identical SVG and PDF files on
the same font and library versions.
