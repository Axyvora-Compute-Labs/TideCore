# Phase 2 · Coastal: moored buoy pilot

**Goal.** Thirty days unattended on a mooring near the shore, at 24 V, with a cellular uplink,
GPS drift alarms, a navigation light, and the pod hanging 5 m below the buoy.

| Item | Reference |
|---|---|
| Drawings | [TC-SCH-201 buoy power system](../hardware/schematics/TC-SCH-201_coastal_buoy_power.pdf), [TC-SCH-202 comms, tether and pod](../hardware/schematics/TC-SCH-202_coastal_comms_tether_pod.pdf) |
| Parts | [TC-BOM-200](../hardware/bom/TC-BOM-200_coastal.csv); pod parts as [TC-BOM-100](../hardware/bom/TC-BOM-100_harbor.csv) with the 24 V changes |
| Wiring | [TC-WIR-200](../hardware/wiring/TC-WIR-200_coastal.csv) |

## Design summary

| Block | Choice |
|---|---|
| Energy | 2 × 200 W PV in series, MPPT 100/20 class, 25.6 V 200 Ah LiFePO4 (5.1 kWh) |
| Sizing | 31.1 W average at the battery, margin 2.08×, 5.5 days autonomy |
| Protection | 80 A MRBF at the battery, PV surge protector, DC breakers, removable bond link |
| Comms | Industrial LTE router, managed switch, GNSS, gateway running the node agent |
| Marking | Yellow flashing light with photocell (to the local authority's rules) |
| Pod | Harbor pod with the 24 V variant on TC-SCH-202: SMBJ33A, −60 V FETs, 22 k / 22 k gate divider, 24 → 19 V converter, Jetson Orin NX 16 GB |

## Before deployment

- **Permissions.** Written approval from the port or maritime authority for the position,
  marking and duration. Check the fisheries and navigation rules for the site.
- **Insurance** that covers third-party damage from the buoy.
- **Mooring design** for the site's depth, current, waves and seabed (proprietary design;
  open builds must use a qualified marine contractor).
- **Recovery plan**: boat, crew, weather limits, and a trigger for early recovery (for example
  a drift alarm or a leak event).

## Shore tests

| ID | Test | Pass |
|---|---|---|
| C1 | Insulation resistance with LK1 open, PV disconnected | Above 1 MΩ from every conductor to BOND at 500 V DC (electronics removed or bypassed) |
| C2 | LVD | Load output turns off at 23.0 V and back on at 25.6 V |
| C3 | Uplink | Telemetry reaches the cloud endpoint over LTE for 72 h with under 1 % loss |
| C4 | Drift alarm | Moving the GNSS antenna 50 m raises the alarm within 5 min |
| C5 | Nav light | Flashes at dusk, off at dawn, on battery for 5 nights with PV disconnected |
| C6 | Pod (24 V variant) | Repeat Harbor tests H1 to H5 at 24 V |

## Deployment tests

| ID | Test | Pass |
|---|---|---|
| C7 | 30-day endurance | No manual intervention; every scheduler mode change logged; telemetry at least 99 % complete |
| C8 | Energy | Daily harvest and state of charge compared with the model; margin above 1.3× measured over the period |
| C9 | Thermal | Pod air and module temperatures stay within limits at full compute in the warmest week |
| C10 | Recovery inspection | No water inside the pod; corrosion, fouling and chafe recorded with photographs |

## Maintenance during the pilot

- Weekly remote review of telemetry, drift and battery trends.
- Visual check from a boat every two weeks: light, panels, mooring, fouling.
- Recover early on: leak event, drift alarm, or three days of falling state of charge.

## Exit gate to Phase 3

- C1 to C10 passed and logged; a written pilot report.
- Measured margin, thermal data and failure log fed into the product designs (TideCore Edge
  and Node).
