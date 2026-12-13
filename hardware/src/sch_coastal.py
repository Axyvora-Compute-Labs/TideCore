"""Coastal (Phase 2) schematics: TC-SCH-201 buoy power system, TC-SCH-202 comms, tether and pod variant.

SPDX-License-Identifier: CERN-OHL-P-2.0
"""
import schemdraw.elements as elm

from circuits import gnd, label2, netlabel
from tcdraw import C_ETH, C_GND, C_NOTE, C_PV, C_PWR, C_RAIL, C_SIG, P, Sheet


def a(ic, name):
    return tuple(ic.absanchors[name])


def sheet_power():
    s = Sheet("TC-SCH-201", "Coastal (Phase 2): buoy power system",
              "2 × 200 W PV · MPPT 100/20 · 25.6 V 200 Ah LiFePO4 · shunt monitor · 24 V distribution", 1, 2,
              notes=[
                  "24 V nominal system. BT1 is 8S LiFePO4 (20.0-29.2 V) with internal BMS rated for 100 A continuous.",
                  "F1 is an 80 A MRBF terminal fuse on the BT1 positive post (or a 100 A class-T fuse). Its interrupt rating must exceed the bank short-circuit current.",
                  "PV1 and PV2 are in series (Voc about 49 V at 25 °C, under 60 V cold). U1 is a 100 V / 20 A class MPPT. SPD1 limits lightning surges on the PV run.",
                  "R1 (100 A / 75 mV shunt) sits on the battery negative. Only BT1- lands on its battery side; every other return lands on 0V.",
                  "The pod feed comes from U1 LOAD so the MPPT LVD (23.0 V off, 25.6 V on) protects BT1. CB2 is the pod breaker; open it before mating J2.",
                  "The DC system floats. Metal parts and anodes are bonded together only; a removable link LK1 to 0V supports insulation testing.",
                  "Same net label = same net on this sheet. Flags with a drawing number continue on that sheet. Wire IDs refer to TC-WIR-200.",
              ])
    # PV string
    s.add(elm.Solar().at((0, 11.0)).down().color("black"))
    s.add(elm.Solar().at((0, 9.0)).down().color("black"))
    s.text((0.45, 11.15), "+", size=11, color=C_PV)
    s.text((0.45, 6.85), "−", size=11, color=C_GND)
    s.text((-0.9, 10.1), "PV1", size=10, ha="right")
    s.text((-0.9, 8.1), "PV2", size=10, ha="right")
    s.text((-0.9, 7.55), "2 × 200 W in series", size=8, color=C_NOTE, ha="right")
    s.text((-0.9, 7.15), "Voc ≈ 49 V · Isc ≈ 11 A", size=8, color=C_NOTE, ha="right")
    j1 = s.block("J1", "PV connector", (4.2, 9.0), (2.2, 2.4), left=[P("1", "l1"), P("2", "l2")],
                 right=[P("1", "r1"), P("2", "r2")], spec=["MC4 pair"])
    s.poly([(0, 11.0), (0, 11.6), (2.0, 11.6), (2.0, a(j1, "l1")[1]), a(j1, "l1")], C_PV)
    s.poly([(0, 7.0), (0, 6.4), (2.0, 6.4), (2.0, a(j1, "l2")[1]), a(j1, "l2")], C_GND)
    s.text((1.0, 11.9), "W1/W2  PV 6 mm²", size=7.5, color=C_PV, ha="center")
    r1, r2 = a(j1, "r1"), a(j1, "r2")
    for rr, c in ((r1, C_PV), (r2, C_GND)):
        s.poly([rr, (rr[0] + 0.8, rr[1])], c)
        s.add(elm.Switch().at((rr[0] + 0.8, rr[1])).right().to((rr[0] + 2.8, rr[1])).color(c))
    s.add(elm.Line().at((r1[0] + 1.8, r1[1] + 0.3)).to((r2[0] + 1.8, r2[1] + 0.3)).linestyle(":").color(C_NOTE))
    s.text((r1[0] + 1.8, r1[1] + 1.25), "CB1", size=9.5, ha="center")
    s.text((r1[0] + 1.8, r1[1] + 0.85), "2P 16 A ≥ 150 VDC", size=7.5, color=C_NOTE, ha="center")
    cx = r1[0] + 4.8
    spd = s.block("SPD1", "DC surge protector", (cx, 5.6), (2.4, 1.6), top=[P("+", "p"), P("−", "m")],
                  right=[P("PE", "pe")], spec=["Type 2 PV SPD ≥ 60 VDC"])
    s.dot((a(spd, "p")[0], r1[1]), C_PV)
    s.dot((a(spd, "m")[0], r2[1]), C_GND)
    s.poly([(a(spd, "p")[0], r1[1]), a(spd, "p")], C_PV, lw=1.3)
    s.poly([(a(spd, "m")[0], r2[1]), a(spd, "m")], C_GND, lw=1.3)
    netlabel(s, a(spd, "pe"), "BOND", C_GND, ha="left", stub=(0.2, 0.0), length=0.6)
    u1 = s.block("U1", "MPPT solar charge controller", (20.0, 9.4), (7.0, 4.8),
                 left=[P("PV+", "pvp"), P("PV−", "pvm")], right=[P("LOAD+", "loadp"), P("LOAD−", "loadm")],
                 bottom=[P("BAT+", "batp"), P("BAT−", "batm"), P("VE.Direct", "data")],
                 spec=["100 V / 20 A class · 24 V LiFePO4 profile · load output with LVD"])
    s.poly([(r1[0] + 2.8, r1[1]), (15.0, r1[1]), (15.0, a(u1, "pvp")[1]), a(u1, "pvp")], C_PV)
    s.poly([(r2[0] + 2.8, r2[1]), a(u1, "pvm")], C_GND)
    # battery chain
    bp, bm, dt = a(u1, "batp"), a(u1, "batm"), a(u1, "data")
    xb = 14.6
    s.poly([bp, (bp[0], 3.2), (xb, 3.2), (xb, 3.0)], C_PWR)
    s.dot((16.4, 3.2), C_PWR)
    netlabel(s, (16.4, 3.2), "+24V_BUS", C_PWR, ha="left", stub=(0.0, -0.9))
    s.add(elm.Switch().at((xb, 3.0)).down().to((xb, 1.0)).color(C_PWR))
    label2(s, (xb - 0.5, 2.2), "S1", "master switch 300 A", ha="right")
    s.add(elm.Fuse().at((xb, 1.0)).down().to((xb, -1.0)).color(C_PWR))
    label2(s, (xb - 0.5, 0.2), "F1", "80 A MRBF (or 100 A class T)", ha="right")
    s.add(elm.Battery().at((xb, -1.2)).down().to((xb, -3.2)).color("black"))
    s.poly([(xb, -1.0), (xb, -1.2)], C_PWR)
    s.text((xb - 0.6, -1.9), "BT1   LiFePO4 25.6 V 200 Ah", size=10, ha="right")
    s.text((xb - 0.6, -2.35), "5.1 kWh · 8S · BMS ≥ 100 A · 80 % usable", size=8, color=C_NOTE, ha="right")
    s.text((xb + 0.35, -1.2), "+", size=11, color=C_PWR)
    s.text((xb + 0.35, -3.6), "−", size=11, color=C_GND)
    s.poly([(xb, -3.2), (xb, -4.0), (15.8, -4.0)], C_GND)
    s.add(elm.Resistor().at((15.8, -4.0)).right().to((18.0, -4.0)).color(C_GND))
    label2(s, (16.9, -3.05), "R1", "shunt 100 A / 75 mV", ha="center")
    s.poly([(18.0, -4.0), (bm[0], -4.0), bm], C_GND)
    s.dot((bm[0], -0.6), C_GND)
    s.poly([(bm[0], -0.6), (bm[0] + 0.9, -0.6)], C_GND)
    gnd(s, (bm[0] + 0.9, -0.6), 0.5)
    s.text((bm[0] + 1.3, -1.3), "0V (load side of R1)", size=7.5, color=C_GND)
    s.text((bp[0] - 0.2, 4.2), "W3 35 mm²", size=7.5, color=C_PWR, ha="right")
    s.text((bm[0] + 0.2, 0.4), "W4 35 mm²", size=7.5, color=C_GND)
    netlabel(s, dt, "VE_DIRECT →202", C_SIG, ha="left", stub=(0.0, -0.8))
    u2 = s.block("U2", "INA228 battery monitor", (16.9, -7.8), (4.8, 3.2),
                 top=[P("IN+", "inp"), P("IN−", "inm")], left=[P("VBUS", "vbus"), P("VS", "vs"), P("GND", "g")],
                 right=[P("SDA", "sda"), P("SCL", "scl")], spec=["85 V bus · ±163.84 mV range · I²C 0x40"])
    s.poly([(16.0, -4.0), (16.0, -4.8), (a(u2, "inp")[0], -4.8), a(u2, "inp")], C_SIG, lw=1.3)
    s.poly([(17.8, -4.0), (17.8, -5.1), (a(u2, "inm")[0], -5.1), a(u2, "inm")], C_SIG, lw=1.3)
    s.dot((16.0, -4.0), C_SIG)
    s.dot((17.8, -4.0), C_SIG)
    netlabel(s, a(u2, "vbus"), "+24V_BUS", C_PWR, ha="right", stub=(-0.3, 0.0))
    netlabel(s, a(u2, "vs"), "3V3_GW (202)", C_RAIL, ha="right", stub=(-0.3, 0.0))
    g2 = a(u2, "g")
    s.poly([g2, (g2[0] - 0.5, g2[1])], C_GND)
    gnd(s, (g2[0] - 0.5, g2[1]), 0.4)
    netlabel(s, a(u2, "sda"), "I2C_SDA →202", C_SIG, ha="left", stub=(0.3, 0.0))
    netlabel(s, a(u2, "scl"), "I2C_SCL →202", C_SIG, ha="left", stub=(0.3, 0.0))
    # pod feed
    lp, lm = a(u1, "loadp"), a(u1, "loadm")
    s.poly([lp, (lp[0] + 0.5, lp[1])], C_PWR)
    s.add(elm.Fuse().at((lp[0] + 0.5, lp[1])).right().to((lp[0] + 2.5, lp[1])).color(C_PWR))
    label2(s, (lp[0] + 1.5, lp[1] - 0.75), "F2", "15 A", ha="center")
    s.poly([(lp[0] + 2.5, lp[1]), (lp[0] + 3.1, lp[1])], C_PWR)
    s.add(elm.Switch().at((lp[0] + 3.1, lp[1])).right().to((lp[0] + 5.1, lp[1])).color(C_PWR))
    label2(s, (lp[0] + 4.1, lp[1] + 1.3), "CB2", "pod breaker 15 A", ha="center")
    j2 = s.block("J2", "Tether connector (buoy)", (35.0, a(u1, "loadp")[1] - 1.1), (3.8, 4.4),
                 left=[P("1  +24V_POD", "p1"), P("2  0V_POD", "p2"), P("3–6  ETH", "eth")],
                 right=[P("tether", "t")], spec=["IP68 · 2 × 4 mm² + Cat6"])
    s.poly([(lp[0] + 5.1, lp[1]), (31.4, lp[1]), (31.4, a(j2, "p1")[1]), a(j2, "p1")], C_PWR)
    s.net((lp[0] + 5.4, lp[1]), "+24V_POD", C_PWR)
    s.poly([lm, (30.8, lm[1]), (30.8, a(j2, "p2")[1]), a(j2, "p2")], C_GND)
    s.text((25.0, lm[1] - 0.45), "W5/W6  6 mm²", size=7.5, color=C_NOTE)
    netlabel(s, a(j2, "eth"), "ETH_POD (202)", C_ETH, ha="right", stub=(-0.3, 0.0))
    t = a(j2, "t")
    s.poly([t, (t[0] + 1.0, t[1])], C_PWR, lw=3.4)
    s.offsheet((t[0] + 1.0, t[1]), "TETHER → TC-SCH-202", direction="right", color=C_PWR)
    # distribution
    for k, (yy, f, rating, out, ref, txt) in enumerate(((2.4, "F3", "5 A", "+12V_AUX", "U3", "Isolated DC-DC 24 → 12 V"),
                                                      (-3.0, "F4", "2 A", "+5V_GW", "U4", "DC-DC 24 → 5 V"))):
        netlabel(s, (25.0, yy), "+24V_BUS", C_PWR, ha="right", stub=(0.0, 0.0))
        s.add(elm.Fuse().at((25.0, yy)).right().to((27.0, yy)).color(C_PWR))
        label2(s, (26.0, yy + 0.95), f, rating, ha="center")
        u = s.block(ref, txt, (31.0, yy - 2.6 / 6), (3.4, 2.6), left=[P("IN+", "inp"), P("IN−", "inm")],
                    right=[P("OUT+", "op"), P("OUT−", "om")],
                    spec=["60 W · 9–36 V in · isolated output" if k == 0 else "2 A · 9–36 V in"])
        s.poly([(27.0, yy), (a(u, "inp")[0], yy), a(u, "inp")], C_PWR)
        im = a(u, "inm")
        s.poly([im, (im[0] - 0.5, im[1])], C_GND)
        gnd(s, (im[0] - 0.5, im[1]), 0.4)
        netlabel(s, a(u, "op"), out + " →202", C_RAIL, ha="left", stub=(0.3, 0.0))
        om = a(u, "om")
        s.poly([om, (om[0] + 0.5, om[1])], C_GND)
        gnd(s, (om[0] + 0.5, om[1]), 0.4)
    # bonding link
    netlabel(s, (29.0, -7.0), "BOND", C_GND, ha="right", stub=(0.0, 0.0))
    s.add(elm.Switch().at((29.0, -7.0)).right().to((31.0, -7.0)).color(C_GND))
    label2(s, (30.0, -6.05), "LK1", "removable bond link", ha="center")
    s.poly([(31.0, -7.0), (31.6, -7.0)], C_GND)
    gnd(s, (31.6, -7.0), 0.4)
    s.text((32.1, -7.8), "0V", size=7.5, color=C_GND)
    s.text((26.0, -8.4), "Anodes, mast and frame bond to BOND.", size=7.5, color=C_NOTE)
    return s.finish("TC-SCH-201_coastal_buoy_power")


def sheet_comms_pod():
    s = Sheet("TC-SCH-202", "Coastal (Phase 2): comms, tether and pod",
              "LTE uplink · managed switch · GPS · nav light · hybrid tether · 24 V pod variant", 2, 2,
              notes=[
                  "Ethernet over the tether is good to 100 m with outdoor gel-filled Cat6. For longer tethers use two media converters and fibre.",
                  "NL1 must meet the local maritime authority's marking rules. A yellow flashing light (IALA special mark) is typical for data buoys.",
                  "U6 runs the tidecore node agent for the surface: it logs U1 over VE.Direct and U2 over I²C, and reports GPS position for drift alarms.",
                  "The pod uses the Harbor pod circuit (TC-SCH-102 and TC-SCH-103) with the 24 V changes in the variant table on this sheet.",
                  "Q2 gate divider changes to 22 k / 22 k at 24 V so Vgs stays within ±20 V at the 29.2 V maximum charge voltage.",
                  "Antenna cables enter the electronics box through bulkhead N-type connectors with lightning arrestors bonded to BOND.",
              ])
    # LTE router and switch
    u7 = s.block("U7", "LTE router", (5.4, 8.6), (3.6, 3.0), left=[P("12V", "v"), P("GND", "g")], top=[P("ANT", "ant")],
                 right=[P("LAN", "lan")], spec=["industrial, 9–30 V DC in"])
    netlabel(s, a(u7, "v"), "+12V_AUX ←201", C_RAIL, ha="right", stub=(-0.3, 0.0))
    gv = a(u7, "g")
    s.poly([gv, (gv[0] - 0.5, gv[1])], C_GND)
    gnd(s, (gv[0] - 0.5, gv[1]), 0.4)
    an = a(u7, "ant")
    s.add(elm.Antenna().at(an).theta(0).color("black"))
    s.text((an[0] + 0.5, an[1] + 1.2), "ANT1  LTE (MIMO)", size=8)
    sw = s.block("SW1", "Managed Ethernet switch", (14.0, 8.6), (3.8, 3.6), left=[P("P1", "p1"), P("P2", "p2")],
                 right=[P("P3", "p3"), P("P4", "p4")], top=[P("12V", "v"), P("GND", "g")], spec=["DIN rail, 12–24 V, VLAN capable"])
    s.poly([a(u7, "lan"), (10.6, a(u7, "lan")[1]), (10.6, a(sw, "p1")[1]), a(sw, "p1")], C_ETH, lw=2.4)
    netlabel(s, a(sw, "v"), "+12V_AUX ←201", C_RAIL, ha="right", stub=(0.0, 0.5))
    netlabel(s, a(sw, "g"), "0V", C_GND, ha="left", stub=(0.0, 0.5), length=0.6)
    netlabel(s, a(sw, "p3"), "ETH_POD →201 (J2)", C_ETH, ha="left", stub=(0.3, 0.0))
    p4 = a(sw, "p4")
    s.poly([p4, (p4[0] + 1.0, p4[1])], C_ETH, lw=2.4)
    s.text((p4[0] + 1.2, p4[1]), "service port", size=8, color=C_ETH)
    # gateway and GNSS
    u6 = s.block("U6", "Surface gateway", (14.0, 0.4), (4.6, 3.6), top=[P("RJ45", "eth"), P("5V", "v5")],
                 left=[P("UART (GPS)", "gps"), P("USB (VE.Direct)", "usb")], right=[P("SDA", "sda"), P("SCL", "scl"), P("3V3", "v33")],
                 spec=["Raspberry Pi CM4 / Pi 4 · node agent"])
    e6 = a(u6, "eth")
    s.poly([e6, (e6[0], 4.6), (10.0, 4.6), (10.0, a(sw, "p2")[1]), a(sw, "p2")], C_ETH, lw=2.4)
    netlabel(s, a(u6, "v5"), "+5V_GW ←201", C_RAIL, ha="left", stub=(0.0, 0.6), length=0.6)
    netlabel(s, a(u6, "usb"), "VE_DIRECT ←201", C_SIG, ha="right", stub=(-0.3, 0.0))
    for an_, nm in (("sda", "I2C_SDA ←201"), ("scl", "I2C_SCL ←201"), ("v33", "3V3_GW →201")):
        netlabel(s, a(u6, an_), nm, C_SIG if an_ != "v33" else C_RAIL, ha="left", stub=(0.3, 0.0))
    u8 = s.block("U8", "GNSS receiver", (4.6, 2.4), (3.2, 2.2), right=[P("TX/RX", "uart")], top=[P("ANT", "ant")],
                 spec=["u-blox M10 class · 3.3 V"])
    s.poly([a(u8, "uart"), (10.3, a(u8, "uart")[1]), (10.3, a(u6, "gps")[1]), a(u6, "gps")], C_SIG, lw=1.3)
    an2 = a(u8, "ant")
    s.add(elm.Antenna().at(an2).theta(0).color("black"))
    s.text((an2[0] + 0.5, an2[1] + 1.2), "ANT2  GNSS", size=8)
    # nav light
    nl = s.block("NL1", "Navigation light", (6.6, -4.4), (3.6, 2.4), left=[P("+12V", "v"), P("0V", "g")],
                 spec=["LED, yellow flashing · photocell · 2 NM"])
    yv = a(nl, "v")[1]
    netlabel(s, (0.0, yv), "+12V_AUX ←201", C_RAIL, ha="right", stub=(0.0, 0.0))
    s.add(elm.Fuse().at((0.0, yv)).right().to((2.0, yv)).color(C_RAIL))
    label2(s, (1.0, yv + 0.95), "F6", "2 A", ha="center")
    s.poly([(2.0, yv), a(nl, "v")], C_RAIL)
    gl = a(nl, "g")
    s.poly([gl, (gl[0] - 0.5, gl[1])], C_GND)
    gnd(s, (gl[0] - 0.5, gl[1]), 0.4)
    # tether and pod
    yt = 4.0
    s.offsheet((25.6, yt), "TETHER ← TC-SCH-201 (J2)", direction="left", color=C_PWR)
    s.poly([(25.6, yt), (30.95, yt)], C_PWR, lw=3.4)
    s.text((28.3, yt - 0.65), "W20 hybrid tether, 15 m", size=8, ha="center")
    s.text((28.3, yt - 1.05), "2 × 4 mm² + Cat6 · PU jacket", size=7.5, color=C_NOTE, ha="center")
    s.box(31.5, yt - 1.8, 38.4, yt + 1.8, color="black", ls="--", fill="#f3f8f8", lw=1.6)
    s.poly([(30.95, yt), (31.5, yt)], "black", lw=1.6)
    s.text((31.65, yt), "tether", size=8.5)
    for k, line in enumerate(("Harbor pod circuit", "TC-SCH-102 and -103", "24 V variant (table)")):
        s.text((35.6, yt + 0.42 - 0.42 * k), line, size=8, color=C_NOTE, ha="center")
    s.text((31.5, yt + 2.54), "Jetson Orin NX 16 GB · 25 W mode", size=8, color=C_NOTE)
    s.text((31.5, yt + 2.14), "IP68 pressure hull · 5 m depth", size=8, color=C_NOTE)
    s.text((31.5, yt + 3.06), "POD   Sealed compute pod", size=10)
    # variant table
    rows = [("Ref", "Harbor 12 V", "Coastal 24 V"),
            ("D1", "SMBJ18A", "SMBJ33A"),
            ("Q1, Q2", "P-FET −30 V", "P-FET −60 V, ≥ 12 A"),
            ("R3 / R4", "100 k / 10 k", "22 k / 22 k"),
            ("U2", "12 → 19 V buck-boost ≥ 60 W", "24 → 19 V buck ≥ 120 W"),
            ("U3", "Orin Nano Dev Kit", "Orin NX 16 GB on Orin Nano carrier"),
            ("U4", "12 → 5 V 1 A", "24 → 5 V 1 A (≥ 36 V in)"),
            ("F1", "7.5 A", "7.5 A")]
    x0, y0, dy = 23.0, 0.9, 0.62
    cw = [3.0, 6.4, 7.6]
    s.text((x0, y0 + 0.8), "Pod variant table (24 V)", size=9.5)
    for i, r in enumerate(rows):
        yy = y0 - dy * i - (0.12 if i else 0.0)
        xx = x0
        for j, c in enumerate(r):
            s.text((xx, yy), c, size=8, color="black" if (i == 0 or j == 0) else C_NOTE)
            xx += cw[j]
        s.add(elm.Line().at((x0 - 0.1, yy - 0.34)).to((x0 + sum(cw), yy - 0.34)).color("#90a4ae" if i == 0 else "#cfd8dc").linewidth(0.8 if i == 0 else 0.6))
    return s.finish("TC-SCH-202_coastal_comms_tether_pod")


if __name__ == "__main__":
    print(sheet_power())
    print(sheet_comms_pod())
