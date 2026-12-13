"""TC-SCH-301: TideCore Node (Phase 3, Bluewater) reference architecture, single-line diagram.

Open blocks are drawn solid. Proprietary blocks are grey and dashed: they plug into the
open software through tidecore/interfaces.py.

SPDX-License-Identifier: CERN-OHL-P-2.0
"""
import schemdraw.elements as elm

from circuits import label2
from tcdraw import C_ETH, C_NOTE, C_PROP, C_PV, C_PWR, C_RAIL, C_SIG, Sheet

PROP_TXT = "#757575"


def blk(s, x0, y0, x1, y1, title, lines=(), prop=False, stack=False):
    """titled block with spec lines; stack=True draws a shadow to show several identical units"""
    edge = C_PROP if prop else "black"
    ls = "--" if prop else "-"
    fill = "#f4f4f4" if prop else "#f5f7fa"
    if stack:
        # only the visible edges of the unit behind, so nothing is drawn across the block's text
        s.poly([(x0 + 0.25, y0), (x0 + 0.25, y0 - 0.25), (x1 + 0.25, y0 - 0.25), (x1 + 0.25, y1 - 0.25), (x1, y1 - 0.25)],
               edge, lw=1.2)
    s.box(x0, y0, x1, y1, color=edge, ls=ls, fill=fill, lw=1.6)
    s.text((x0 + 0.25, y1 - 0.42), title, size=9.5, color=PROP_TXT if prop else "black")
    for k, ln in enumerate(lines):
        s.text((x0 + 0.25, y1 - 0.9 - 0.4 * k), ln, size=7.5, color=PROP_TXT if prop else C_NOTE)
    if prop:
        s.text((x1 - 0.2, y0 + 0.3), "PROPRIETARY", size=6.5, color=C_PROP, ha="right")


def fuse(s, x, y, ref, val, color=C_PWR, length=1.8):
    s.add(elm.Fuse().at((x, y)).right().to((x + length, y)).color(color))
    label2(s, (x + length / 2, y + 0.95), ref, val, ha="center")


def sheet_node():
    s = Sheet("TC-SCH-301", "Bluewater (Phase 3): TideCore Node reference",
              "48 V single-line diagram · 3.0 kWp PV · 30.7 kWh LiFePO4 · 4 × compute", 1, 1,
              status="Reference design",
              notes=[
                  "Single-line diagram: each power line stands for a +/− pair and the 0V return runs through the shunt R1. "
                  "This is a reference architecture; build drawings are issued per production unit.",
                  "48 V nominal: 16S LiFePO4, 40-58.4 V. String Voc at the coldest expected temperature must stay below the MPPT input limit "
                  "(250 V class here: four modules of up to about 50 V Voc per string).",
                  "Each compute module has its own fuse, load switch and DC-DC. U10 sheds compute load by priority as the battery runs down "
                  "and keeps the network and navigation loads on.",
                  "Grey dashed blocks are proprietary to Axyvora Compute Labs. They plug into the open software through tidecore/interfaces.py "
                  "(tidecore_fleet, tidecore_thermal). Everything else on this sheet is open.",
                  "Sizing from the open energy model: 3.0 kWp PV, 30.7 kWh storage, about 210 W average load at the battery, energy margin 2.3×. "
                  "See docs/energy-model.md.",
                  "TideCore Edge uses the same architecture at 24 V: 600 W PV, 25.6 V 300 Ah (7.7 kWh) and 2 × Orin NX.",
              ])
    # ---------------- PV strings and MPPTs
    for (yc, pv, mp, q, f) in ((11.4, "PV1  String A", "U1  MPPT 1", "Q1 + SPD1", "F1"),
                               (7.8, "PV2  String B", "U2  MPPT 2", "Q2 + SPD2", "F2")):
        blk(s, 0.0, yc - 1.0, 4.6, yc + 1.0, pv, ["4 × 375 W · 1.5 kWp", "Voc < 250 V when cold"])
        s.poly([(4.6, yc), (5.0, yc)], C_PV)
        s.add(elm.Switch().at((5.0, yc)).right().to((6.6, yc)).color(C_PV))
        s.text((5.8, yc + 0.8), q, size=8, ha="center")
        s.poly([(6.6, yc), (7.6, yc)], C_PV)
        blk(s, 7.6, yc - 1.0, 12.4, yc + 1.0, mp, ["250 V PV in · ≥ 35 A out", "48 V LiFePO4 profile"])
        s.poly([(12.4, yc), (13.0, yc)], C_PWR)
        fuse(s, 13.0, yc, f, "50 A")
        s.poly([(14.8, yc), (17.0, yc)], C_PWR, lw=2.0)
        s.dot((17.0, yc), C_PWR)
    # ---------------- 48 V bus
    s.poly([(17.0, -2.8), (17.0, 12.0)], C_PWR, lw=4.5)
    s.text((17.0, 13.75), "+48V_BUS", size=9.5, color=C_PWR, ha="center")
    s.text((17.0, 13.3), "51.2 V nominal · 40–58.4 V", size=7.5, color=C_PWR, ha="center")
    # ---------------- battery and monitor
    blk(s, 5.8, 1.6, 12.4, 4.4, "BT1  LiFePO4 51.2 V 600 Ah", ["30.7 kWh · 16S · 80 % usable", "BMS with contactor · CAN to U10"])
    s.poly([(12.4, 3.0), (12.8, 3.0)], C_PWR, lw=2.0)
    s.add(elm.Switch().at((12.8, 3.0)).right().to((14.2, 3.0)).color(C_PWR))
    label2(s, (13.5, 2.45), "S1", "isolator", ha="center")
    s.poly([(14.2, 3.0), (14.6, 3.0)], C_PWR, lw=2.0)
    fuse(s, 14.6, 3.0, "F3", "class T 125 A")
    s.poly([(16.4, 3.0), (17.0, 3.0)], C_PWR, lw=2.0)
    s.dot((17.0, 3.0), C_PWR)
    blk(s, 5.8, -1.8, 12.4, 0.6, "R1 + U9  Battery monitor", ["200 A / 50 mV shunt on BT1−", "INA228 · I²C to U10"])
    s.poly([(9.1, 1.6), (9.1, 0.6)], "#37474f", lw=2.0)
    s.text((9.35, 1.1), "BT1−", size=7.5, color="#37474f")
    # ---------------- row A: auxiliary 12 V
    ya = 11.4
    s.dot((17.0, ya), C_PWR)
    s.poly([(17.0, ya), (17.6, ya)], C_PWR)
    fuse(s, 17.6, ya, "F4", "10 A")
    s.poly([(19.4, ya), (20.0, ya)], C_PWR)
    blk(s, 20.0, ya - 1.0, 24.6, ya + 1.0, "U3  DC-DC 12 V", ["48 → 12 V, isolated", "150 W"])
    s.poly([(24.6, ya), (26.6, ya)], C_RAIL)
    s.text((24.75, ya + 0.3), "+12V_AUX", size=7.5, color=C_RAIL)
    s.dot((26.6, ya), C_RAIL)
    s.poly([(27.6, 12.6), (26.6, 12.6), (26.6, 9.6), (27.6, 9.6)], C_RAIL)
    blk(s, 27.6, 11.6, 33.6, 13.6, "SW1 + RT1  Network", ["managed switch (VLAN)", "backhaul router · 5G / fibre"])
    blk(s, 27.6, 8.6, 33.6, 10.6, "NL1 + AIS1  Navigation", ["nav light · AIS class B · GNSS"])
    # ---------------- row B: always-on supervisor
    yb = 6.6
    s.dot((17.0, yb), C_PWR)
    s.poly([(17.0, yb), (17.6, yb)], C_PWR)
    fuse(s, 17.6, yb, "F5", "2 A")
    s.poly([(19.4, yb), (20.0, yb)], C_PWR)
    blk(s, 20.0, yb - 0.9, 24.6, yb + 0.9, "U4  DC-DC 5 V", ["48 → 5 V, always on", "10 W"])
    s.poly([(24.6, yb), (27.6, yb)], C_RAIL)
    s.text((24.75, yb + 0.3), "+5V_SUP", size=7.5, color=C_RAIL)
    blk(s, 27.6, 5.4, 33.6, 7.8, "U10  Supervisor MCU", ["watchdog · leak · temperature", "load shedding (TC-SCH-103)"])
    # ---------------- row C: compute ×4
    yc = 2.4
    s.dot((17.0, yc), C_PWR)
    s.poly([(17.0, yc), (17.6, yc)], C_PWR)
    fuse(s, 17.6, yc, "F6–F9", "5 A each")
    s.poly([(19.4, yc), (20.0, yc)], C_PWR)
    blk(s, 20.0, yc - 1.0, 24.6, yc + 1.0, "SW2–SW5  eFuses", ["48 V, current limited", "four channels"], stack=True)
    s.poly([(24.85, yc), (27.6, yc)], C_PWR)
    blk(s, 27.6, yc - 1.0, 33.6, yc + 1.0, "U5–U8  DC-DC ×4", ["48 V → compute input · ≥ 90 W"], stack=True)
    s.poly([(33.6, yc), (35.6, yc)], C_RAIL)
    blk(s, 35.6, yc - 1.4, 42.4, yc + 1.4, "U11–U14  Compute ×4", ["Jetson AGX Orin class · 15–60 W each",
                                                                 "about 160 W average for all four"], stack=True)
    s.poly([(29.0, 5.4), (29.0, 4.4), (22.6, 4.4), (22.6, yc + 1.0)], C_SIG, lw=1.4)
    s.text((25.9, 4.65), "EN ×4", size=7.5, color=C_SIG, ha="center")
    # ---------------- row D: thermal (proprietary)
    yd = -2.4
    s.dot((17.0, yd), C_PWR)
    s.poly([(17.0, yd), (17.6, yd)], C_PWR)
    fuse(s, 17.6, yd, "F10", "10 A")
    s.poly([(19.4, yd), (20.0, yd)], C_PWR)
    blk(s, 20.0, yd - 1.2, 27.0, yd + 1.2, "Thermal controller", ["pumps and valves · CAN to U10", "plug-in: tidecore_thermal"], prop=True)
    s.add(elm.Line().at((27.0, yd)).to((29.0, yd)).color(C_PROP).linestyle("--").linewidth(1.6))
    blk(s, 29.0, yd - 1.2, 35.6, yd + 1.2, "Seawater heat exchanger", ["cold plates · hull loop"], prop=True)
    s.add(elm.Line().at((35.6, yd)).to((39.0, yd)).color(C_PROP).linestyle("--").linewidth(1.6))
    s.add(elm.Line().at((39.0, yd)).to((39.0, yc - 1.65)).color(C_PROP).linestyle("--").linewidth(1.6))
    s.text((36.0, yd + 0.3), "coolant loop", size=7.5, color=PROP_TXT)
    # ---------------- network
    s.poly([(38.6, yc + 1.4), (38.6, 12.6), (33.6, 12.6)], C_ETH, lw=2.2)
    s.text((38.85, 8.2), "Ethernet ×4", size=7.5, color=C_ETH)
    s.poly([(33.6, 7.0), (36.8, 7.0), (36.8, 12.1), (33.6, 12.1)], C_ETH, lw=2.2)
    s.poly([(30.6, 13.6), (30.6, 15.0), (35.6, 15.0)], C_ETH, lw=2.2)
    s.text((30.85, 15.3), "5G / fibre backhaul", size=7.5, color=C_ETH)
    blk(s, 35.6, 14.0, 42.4, 16.0, "Fleet orchestrator · cloud", ["plug-in: tidecore_fleet", "scheduling · billing · fleet health"], prop=True)
    # ---------------- mechanical (proprietary) and legend
    blk(s, 0.0, -3.6, 4.6, -1.2, "Hull and mooring", ["floats · pod · anchors"], prop=True)
    s.box(0.0, -5.5, 1.2, -4.9, color="black", ls="-", fill="#f5f7fa", lw=1.4)
    s.text((1.5, -5.2), "open: drawings CERN-OHL-P-2.0 · code Apache-2.0 · docs CC BY 4.0", size=7.5, color=C_NOTE)
    s.box(0.0, -6.5, 1.2, -5.9, color=C_PROP, ls="--", fill="#f4f4f4", lw=1.4)
    s.text((1.5, -6.2), "proprietary: Axyvora Compute Labs, reached through tidecore/interfaces.py", size=7.5, color=C_NOTE)
    return s.finish("TC-SCH-301_bluewater_node_reference")


if __name__ == "__main__":
    print(sheet_node())
