"""Regenerate every TideCore schematic sheet (SVG, PDF and PNG) into hardware/schematics/.

Run from anywhere:  python hardware/src/build_all.py

SPDX-License-Identifier: CERN-OHL-P-2.0
"""
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import sch_bluewater  # noqa: E402
import sch_coastal  # noqa: E402
import sch_harbor  # noqa: E402
import sch_pwr01  # noqa: E402
import sch_shoreline  # noqa: E402

SHEETS = [
    ("TC-SCH-001", sch_shoreline.sheet_power),
    ("TC-SCH-002", sch_shoreline.sheet_signal),
    ("TC-SCH-101", sch_harbor.sheet_surface),
    ("TC-SCH-102", sch_harbor.sheet_pod_power),
    ("TC-SCH-103", sch_harbor.sheet_pod_supervisor),
    ("TC-SCH-201", sch_coastal.sheet_power),
    ("TC-SCH-202", sch_coastal.sheet_comms_pod),
    ("TC-SCH-301", sch_bluewater.sheet_node),
    ("TC-SCH-901", sch_pwr01.sheet_pwr01),
]


def main(only=None):
    t0 = time.time()
    for number, fn in SHEETS:
        if only and number not in only:
            continue
        out = fn()
        print(f"{number}  ->  {os.path.relpath(out)}.(svg|pdf|png)")
    print(f"built in {time.time() - t0:.1f} s")


if __name__ == "__main__":
    main(set(sys.argv[1:]) or None)
