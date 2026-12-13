# Energy model

The open energy model in [`software/tidecore/energy_model.py`](../software/tidecore/energy_model.py)
sizes every phase and product from the same few assumptions. Run it with:

```bash
cd software
python3 tools/resource_model.py                       # table
python3 tools/resource_model.py --csv model.csv --plot sim.png   # CSV and a 7-day simulation plot
```

## Method

For each module:

| Quantity | Formula |
|---|---|
| Harvest (Wh/day) | PV watts × peak sun hours × controller efficiency × derating |
| Stored (Wh/day) | harvest × battery charge efficiency |
| Load at the battery (W) | Σ device watts ÷ converter efficiency + overhead |
| Demand (Wh/day) | Σ (device watts × hours/day) ÷ converter efficiency + overhead × 24 |
| **Energy margin** | stored ÷ demand. Above 1.0 the sun covers the load; the design target is **1.3 or more** |
| **Autonomy (h)** | usable battery energy ÷ load at the battery: hours with no sun at all |

The 7-day simulation steps a sine-shaped solar day (06:00 to 18:00) whose integral equals the
peak-sun-hours figure, runs duty-cycled loads around solar noon, and clips the battery between
its usable floor and full.

## Assumptions

| Parameter | Value | Note |
|---|---|---|
| Peak sun hours | 5.0 h/day | Coastal India averages about 4.5–5.5; replace with the site's measured value |
| PV derating | 0.85 | Heat, soiling, salt film, wiring |
| Controller efficiency | PWM 0.75, MPPT 0.95 | PWM pulls an 18 V panel down to battery voltage |
| SLA battery | 50 % usable, 85 % charge efficiency | Shallow cycling for life |
| LiFePO4 battery | 80 % usable, 96 % charge efficiency | |
| Converter efficiency | 0.88 to 0.95 | Per module, set in the model |

## Results

| Module | PV (W) | Controller | Battery | Usable (Wh) | Load at battery (W) | Stored (Wh/day) | Demand (Wh/day) | Margin | Autonomy (h) | PV for 1.3× (W) |
|---|---|---|---|---|---|---|---|---|---|---|
| Shoreline bench kit | 20 | PWM | 12 V 7 Ah SLA | 42 | 6.4 | 54.2 | 153.6 | 0.35 | 6.6 | 74 |
| Shoreline, duty-cycled | 20 | PWM | 12 V 7 Ah SLA | 42 | 6.4 | 54.2 | 41.1 | 1.32 | 6.6 | 20 |
| Harbor sealed pod | 100 | MPPT | 12.8 V 50 Ah LiFePO4 | 512 | 10.6 | 387.6 | 255.0 | 1.52 | 48.2 | 86 |
| Coastal buoy pilot | 400 | MPPT | 25.6 V 200 Ah LiFePO4 | 4096 | 31.1 | 1550.4 | 746.6 | 2.08 | 131.7 | 250 |
| TideCore Edge | 600 | MPPT | 25.6 V 300 Ah LiFePO4 | 6144 | 49.4 | 2325.6 | 1184.9 | 1.96 | 124.4 | 397 |
| TideCore Node | 3000 | MPPT | 51.2 V 600 Ah LiFePO4 | 24576 | 210.3 | 11628.0 | 5046.3 | 2.30 | 116.9 | 1693 |

Reading the table:

- **Shoreline** cannot run around the clock (margin 0.35). It needs either about 74 W of panel or
  a duty cycle of about 6 hours a day, which is what the scheduler is for.
- **Harbor** onward have margins of 1.5 to 2.3 and at least two days of autonomy, so a run of
  cloudy days drains the battery instead of stopping the node.
- The products leave headroom for the thermal loop and for sites with fewer sun hours.

## Updating the model

The tests in [`software/tests/test_model.py`](../software/tests/test_model.py) guard the
conclusions above (Phase 0 is not sustainable at 24 h; later phases keep a margin of 1.3 and
24 h of autonomy). When a phase produces measured values (Phase 0 experiments E2 and E3,
Harbor H8, Coastal C8), update the module definition, rerun the tests, and record the change in
[`CHANGELOG.md`](../CHANGELOG.md).
