# Telemetry

The node agent ([`software/tidecore/node.py`](../software/tidecore/node.py)) samples the power
monitor, estimates state of charge, applies the power scheduler and publishes the result.

## HTTP endpoints

| Endpoint | Response |
|---|---|
| `GET /telemetry` | Latest sample as JSON (below) |
| `GET /health` | `ok` while the agent runs |

Default port 8080 (`--port`). The endpoint has no authentication: keep it on the node's local
network or behind the gateway's firewall.

## JSON format

Defined by [`schemas/telemetry.schema.json`](../schemas/telemetry.schema.json) (JSON Schema
2020-12). Example:

```json
{
  "node": "tidecore-shoreline-01",
  "t": 1797156000.2,
  "volts": 12.874,
  "amps": 0.4812,
  "watts": 6.195,
  "soc": 78.4,
  "mode": "FULL",
  "wh_consumed": 12.4471,
  "actions": []
}
```

| Field | Type | Unit | Meaning |
|---|---|---|---|
| `node` | string | | Host name of the node |
| `t` | number | s | Sample time, Unix seconds |
| `volts` | number | V | Bus voltage at the monitor |
| `amps` | number | A | Current through the shunt; positive means the load is drawing from the battery |
| `watts` | number | W | Load power |
| `soc` | number | % | Estimated battery state of charge, 0–100 |
| `mode` | string | | Scheduler mode: `FULL`, `ECO`, `SURVIVAL` or `SHUTDOWN` |
| `wh_consumed` | number | Wh | Energy used since the agent started |
| `actions` | array of strings | | Commands issued at this sample because the mode changed (logged but not run without `--live`) |

Consumers must ignore fields they do not know, so fields can be added without a version change.
Removing or renaming a field needs a new schema version.

## CSV log

`--csv` (default `logs/power.csv`) appends one row per sample:

`unix_t, bus_v, current_a, power_w, soc_pct, mode, wh_total`

## Scheduler modes

| Mode | Default entry condition (SLA defaults) | Allowed jobs |
|---|---|---|
| FULL | SoC ≥ 70 %, or sun above 10 W and SoC ≥ 55 % | everything |
| ECO | SoC ≥ 55 % | services; batch jobs paused |
| SURVIVAL | below ECO | telemetry only |
| SHUTDOWN | SoC < 50 % and bus voltage < 11.8 V | clean shutdown, `shutdown -h +1` |

Climbing to a higher mode needs 3 % of extra state of charge (hysteresis), so the node does not
toggle at a threshold. Thresholds live in `tidecore.scheduler.Thresholds`; use LiFePO4 values from
Harbor onward. The charge controller's LVD remains the hardware backstop below SHUTDOWN.
