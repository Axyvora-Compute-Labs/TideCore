# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Axyvora Compute Labs
"""Print / export the phase-by-phase resource model and a 7-day simulation plot.

    python tools/resource_model.py                 # table to stdout
    python tools/resource_model.py --csv out.csv --plot out.png
"""
import argparse
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tidecore.energy_model import ALL_MODULES, all_summaries, simulate_days  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv")
    ap.add_argument("--plot")
    a = ap.parse_args()
    rows = all_summaries()
    keys = list(rows[0])
    for r in rows:
        print("\n" + r["module"])
        for k in keys[1:]:
            print(f"  {k:<26} {r[k]}")
    if a.csv:
        with open(a.csv, "w", newline="") as f:
            w = csv.DictWriter(f, keys)
            w.writeheader()
            w.writerows(rows)
    if a.plot:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        cloudy = [1, 1, 0.3, 0.25, 0.6, 1, 1]
        fig, ax = plt.subplots(figsize=(10, 4.2), dpi=120)
        for fn in ALL_MODULES:
            m = fn()
            s = simulate_days(m, 7, cloudy)
            ax.plot([p[0] / 24 for p in s], [p[1] * 100 for p in s], label=m.name, lw=1.6)
        ax.axvspan(2, 4, color="0.85", zorder=0)
        ax.text(3, 3, "2 cloudy days", ha="center", fontsize=9, color="0.35")
        ax.set_xlabel("day")
        ax.set_ylabel("battery state of charge (%)")
        ax.set_ylim(0, 102)
        ax.spines[["top", "right"]].set_visible(False)
        ax.legend(fontsize=8, frameon=False, ncol=2, loc="lower left")
        ax.set_title("7-day battery simulation per module (clouds on days 3–4)", loc="left")
        fig.tight_layout()
        fig.savefig(a.plot)


if __name__ == "__main__":
    main()
