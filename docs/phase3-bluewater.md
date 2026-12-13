# Phase 3 · Bluewater: products

Bluewater turns the pilot into two products. Both share one architecture, shown for the larger
one on [TC-SCH-301](../hardware/schematics/TC-SCH-301_bluewater_node_reference.pdf).

| | TideCore Edge | TideCore Node |
|---|---|---|
| Use | Edge inference near the coast: monitoring, vision, sensing | Floating compute raft: batch AI jobs and inference |
| PV | 600 W | 3.0 kWp (2 strings × 4 × 375 W) |
| Battery | 25.6 V 300 Ah LiFePO4 (7.7 kWh) | 51.2 V 600 Ah LiFePO4 (30.7 kWh) |
| System voltage | 24 V | 48 V |
| Compute | 2 × Jetson Orin NX | 4 × Jetson AGX Orin class |
| Average load at the battery | 49 W | 210 W |
| Energy margin (model) | 1.96× | 2.3× |
| Autonomy at full load | 5.2 days | 4.9 days |
| Uplink | LTE / 5G | 5G or fibre |

Numbers come from the open energy model at 5 peak sun hours; see
[energy-model.md](energy-model.md).

![TC-SCH-301](../hardware/schematics/TC-SCH-301_bluewater_node_reference.png)

## What is open and what is not

On TC-SCH-301, solid blocks are open and grey dashed blocks are proprietary:

- **Open:** the electrical architecture, protection scheme, battery monitoring, supervisor,
  load shedding, node agent and telemetry. Anyone can build, study and improve these.
- **Proprietary:** the thermal loop (seawater heat exchanger, pumps and their controller), the
  hull, pod and mooring, and the fleet orchestrator in the cloud. They reach the open stack only
  through `tidecore/interfaces.py`, so the open system runs without them.

## Design notes

1. **48 V** keeps currents low: 3 kW of PV is about 60 A at the bus instead of about 235 A at 12 V.
2. **Two strings, two MPPTs.** Shade or fouling on one string does not drag down the other, and
   one controller can fail without losing all charging.
3. **Per-module power path.** Each compute module has its own fuse, eFuse and DC-DC. The
   supervisor sheds compute modules one at a time as the battery runs down and keeps
   networking and navigation powered to the end.
4. **Class T battery fuse** because a 30 kWh LiFePO4 bank can deliver a very high short-circuit
   current.

## Product readiness checklist

- [ ] Coastal exit gate passed
- [ ] Thermal loop qualified at full compute in the warmest month (proprietary)
- [ ] EMC and marine environmental testing to the target markets' standards
- [ ] Production drawings and BOMs released per unit (from the TC-SCH-301 reference)
- [ ] Service manual and spare-parts list
