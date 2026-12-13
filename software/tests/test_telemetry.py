# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Axyvora Compute Labs
"""The node agent's telemetry must match schemas/telemetry.schema.json."""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from tidecore import node  # noqa: E402

SCHEMA_PATH = os.path.join(os.path.dirname(ROOT), "schemas", "telemetry.schema.json")
TYPES = {"string": str, "number": (int, float), "array": list, "object": dict}


def minimal_validate(obj, schema):
    """Small validator for the keywords used in telemetry.schema.json (no dependency needed)."""
    errors = []
    for key in schema.get("required", []):
        if key not in obj:
            errors.append(f"missing {key}")
    for key, rule in schema.get("properties", {}).items():
        if key not in obj:
            continue
        v = obj[key]
        if "type" in rule and not (isinstance(v, TYPES[rule["type"]]) and not isinstance(v, bool)):
            errors.append(f"{key}: expected {rule['type']}")
            continue
        if "enum" in rule and v not in rule["enum"]:
            errors.append(f"{key}: {v!r} not in {rule['enum']}")
        if "minimum" in rule and v < rule["minimum"]:
            errors.append(f"{key}: below minimum")
        if "maximum" in rule and v > rule["maximum"]:
            errors.append(f"{key}: above maximum")
        if rule.get("type") == "array" and "items" in rule:
            errors += [f"{key}[]: expected {rule['items']['type']}" for x in v
                       if not isinstance(x, TYPES[rule["items"]["type"]])]
    return errors


def run_agent(tmp_path, samples=3):
    csv_path = tmp_path / "power.csv"
    node.main(["--simulate", "--max-samples", str(samples), "--interval", "0",
               "--port", "0", "--csv", str(csv_path)])
    with node.LOCK:
        return dict(node.STATE), csv_path


def test_telemetry_matches_schema(tmp_path):
    tele, _ = run_agent(tmp_path)
    with open(SCHEMA_PATH, encoding="utf-8") as f:
        schema = json.load(f)
    assert minimal_validate(tele, schema) == []
    try:
        import jsonschema
    except ImportError:
        return
    jsonschema.validate(tele, schema)


def test_csv_log_has_one_row_per_sample(tmp_path):
    _, csv_path = run_agent(tmp_path, samples=4)
    lines = csv_path.read_text().strip().splitlines()
    assert lines[0] == "unix_t,bus_v,current_a,power_w,soc_pct,mode,wh_total"
    assert len(lines) == 1 + 4
