# Phase 1 · Harbor: sealed pod, tank and dock

**Goal.** Run a Jetson-class computer inside a sealed pod, cooled by water, powered from a
floating surface box through a hybrid tether. Prove that the pod protects itself from leaks,
heat, wrong polarity and flat batteries.

| Item | Reference |
|---|---|
| Drawings | [TC-SCH-101 surface power box](../hardware/schematics/TC-SCH-101_harbor_surface_power.pdf), [TC-SCH-102 pod power train](../hardware/schematics/TC-SCH-102_harbor_pod_power.pdf), [TC-SCH-103 pod supervisor](../hardware/schematics/TC-SCH-103_harbor_pod_supervisor.pdf) |
| Parts | [TC-BOM-100](../hardware/bom/TC-BOM-100_harbor.csv) (assemblies `surface` and `pod`) |
| Wiring | [TC-WIR-100](../hardware/wiring/TC-WIR-100_harbor.csv) |

## Design summary

| Block | Choice | Why |
|---|---|---|
| Energy | 100 W PV, MPPT 75/15 class, 12.8 V 50 Ah LiFePO4 | Margin 1.52×, 48 h autonomy at 10.6 W |
| Pod feed | From the controller load output, 15 A fuse and breaker | The LVD (12.0 V off, 13.0 V on) protects the battery if software fails |
| Pod input | 7.5 A fuse, SMBJ18A clamp, P-FET reverse-polarity switch | A swapped tether pair or a surge cannot damage the pod |
| Compute rail | P-FET high-side switch driven by the supervisor | The Jetson starts only when the supervisor allows it |
| Supervisor | RP2040 on its own always-on 5 V supply | Leak, temperature and voltage watch that does not depend on the Jetson |
| Sensing | INA226 at the battery and at the pod input, BME280 pod air, MS5837 depth | Energy accounting at both ends of the tether, plus pod climate |

## Build sequence

1. **Surface box on the bench.** Wire TC-SCH-101 with BT1 isolated (S1 open). Close S1, check
   that U1 reads the battery, then connect the panel. Set the U1 load output LVD to 12.0 V off
   and 13.0 V on.
2. **Pod power train on the bench**, fed from a current-limited supply set to 13 V, 1 A:
   - Reverse the supply leads: the current must stay near zero (test H1).
   - Restore polarity: +12V_P present, compute rail off while JETSON_EN is low.
   - Drive JETSON_EN high from a 3.3 V source: +12V_SW and +19V appear.
3. **Supervisor.** Program U5 (watchdog, leak inputs, BME280 and INA226 polling, UART link,
   JETSON_EN control). Check the leak inputs read about 3.3 V dry and under 1.5 V with the
   probes bridged by a wet cloth.
4. **Dry integration.** Pod electronics in the open hull, tether connected, full load for 4 h on
   the bench. Record pod air temperature against time.
5. **Hull tests** to the enclosure maker's procedure: vacuum hold before every immersion.
6. **Tank**, then **dock**.

## Tests

| ID | Test | Pass |
|---|---|---|
| H1 | Reverse polarity at the pod input, current-limited | Under 1 mA reverse current; no damage |
| H2 | Boot gating | Jetson stays off until JETSON_EN is high; starts every time in 10 trials |
| H3 | Leak response | Wet probe → UART shutdown request → JETSON_EN low within 60 s; event logged |
| H4 | Over-temperature response | Pod air forced above 50 °C → orderly shutdown |
| H5 | Brown-out | Supply ramped down to the LVD and back up → supervisor recovers, Jetson restarts without manual action |
| H6 | Hull integrity | Vacuum hold per the enclosure procedure; no moisture after 24 h in the tank (BME280 humidity steady) |
| H7 | Thermal in water | Jetson at 7 W and 15 W modes in the tank for 8 h; record water, pod air and module temperatures for the thermal model |
| H8 | Energy at the dock | 7 days on solar at the dock; battery state of charge never below 20 %; energy margin compared with the model (1.52×) |
| H9 | Network | Ethernet over the 10 m tether: no link drops over 7 days |

## Exit gate to Phase 2

- H1 to H9 passed and logged.
- Thermal data from H7 delivered to the thermal model (proprietary) and the open derating
  limits updated.
- Supervisor firmware tagged and its behaviour written up.
- Permits and a mooring site identified for Coastal (see [phase2-coastal.md](phase2-coastal.md)).
