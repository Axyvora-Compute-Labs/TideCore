# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Axyvora Compute Labs
"""Main node agent: sample INA219, estimate SoC, run scheduler, log CSV,
serve JSON telemetry over the Ethernet switch.

Run on the compute module:
    python -m tidecore.node --csv logs/power.csv --port 8080
    python -m tidecore.node --simulate          # no hardware
Then from any laptop on the switch:  curl http://<pi-ip>:8080/telemetry
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import socket
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from .battery import SocEstimator
from .ina219 import open_sensor
from .interfaces import LocalOnlyOrchestrator, load_plugin
from .scheduler import PowerScheduler, default_jobs

STATE: dict = {}
LOCK = threading.Lock()


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path.startswith("/telemetry"):
            with LOCK:
                body = json.dumps(STATE, indent=1).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(body)
        elif self.path == "/health":
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"ok")
        else:
            self.send_response(404)
            self.end_headers()

    def log_message(self, *a):
        pass


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--simulate", action="store_true")
    ap.add_argument("--interval", type=float, default=2.0)
    ap.add_argument("--csv", default="logs/power.csv")
    ap.add_argument("--port", type=int, default=8080)
    ap.add_argument("--capacity-ah", type=float, default=7.0)
    ap.add_argument("--start-soc", type=float, default=80.0)
    ap.add_argument("--chem", default="SLA", choices=["SLA", "LFP"])
    ap.add_argument("--live", action="store_true", help="actually run start/stop/shutdown commands")
    ap.add_argument("--max-samples", type=int, default=0)
    a = ap.parse_args(argv)

    sensor = open_sensor(simulate=a.simulate)
    soc = SocEstimator(a.capacity_ah, a.start_soc, a.chem)
    sched = PowerScheduler(jobs=default_jobs(), dry_run=not a.live)
    fleet = load_plugin("tidecore_fleet", "Orchestrator", LocalOnlyOrchestrator)
    node_id = socket.gethostname()

    srv = ThreadingHTTPServer(("0.0.0.0", a.port), Handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()

    os.makedirs(os.path.dirname(a.csv) or ".", exist_ok=True)
    new = not os.path.exists(a.csv)
    f = open(a.csv, "a", newline="")
    w = csv.writer(f)
    if new:
        w.writerow(["unix_t", "bus_v", "current_a", "power_w", "soc_pct", "mode", "wh_total"])

    wh, last, n = 0.0, time.time(), 0
    print(f"[node] {node_id} serving http://0.0.0.0:{a.port}/telemetry ; logging {a.csv}")
    try:
        while True:
            r = sensor.read()
            dt = r.t - last
            last = r.t
            wh += r.power_w * dt / 3600
            s = soc.update(r.current_a, r.supply_v, dt)
            mode = sched.decide(s, r.supply_v)
            actions = sched.apply(mode)
            row = [round(r.t, 1), round(r.supply_v, 3), round(r.current_a, 4),
                   round(r.power_w, 3), round(s, 1), sched.mode.value, round(wh, 4)]
            w.writerow(row)
            f.flush()
            tele = dict(node=node_id, t=r.t, volts=row[1], amps=row[2], watts=row[3],
                        soc=row[4], mode=row[5], wh_consumed=row[6], actions=actions)
            fleet.report(node_id, tele)
            with LOCK:
                STATE.clear()
                STATE.update(tele)
            n += 1
            if a.max_samples and n >= a.max_samples:
                break
            time.sleep(a.interval)
    except KeyboardInterrupt:
        pass
    finally:
        f.close()
        srv.shutdown()


if __name__ == "__main__":
    main()
