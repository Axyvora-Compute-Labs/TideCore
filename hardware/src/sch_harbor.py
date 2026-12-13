"""Harbor (Phase 1) schematics.

TC-SCH-101 surface power box · TC-SCH-102 pod power train · TC-SCH-103 pod supervisor and sensors

SPDX-License-Identifier: CERN-OHL-P-2.0
"""
import schemdraw.elements as elm

from circuits import gnd, high_side_switch, i2c_bus, drop, input_protection, label2, leak_input, led_indicator, netlabel, rail
from tcdraw import C_ETH, C_GND, C_NOTE, C_PV, C_PWR, C_RAIL, C_SIG, P, Sheet


def a(ic, name):
    return tuple(ic.absanchors[name])


def sheet_surface():
    s = Sheet("TC-SCH-101", "Harbor (Phase 1): surface power box",
              "100 W PV · MPPT · 12.8 V 50 Ah LiFePO4 · shunt monitor · pod feed · gateway", 1, 3,
              notes=[
                  "F1 (30 A MRBF or MIDI) mounts on the BT1 positive post or within 150 mm of it. S1 is the battery isolator; open it before any work.",
                  "BT1 must have an internal BMS with over-current, over/under-voltage and over-temperature cut-off. U1 profile: LiFePO4, "
                  "absorption 14.2 V, float 13.5 V, no equalisation.",
                  "R1 is a Kelvin shunt on the battery negative. Only BT1- lands on its battery side; every other negative return lands on its "
                  "load side (0V) so U2 measures all battery current.",
                  "The pod is fed from U1 LOAD so the MPPT low-voltage disconnect (12.0 V off, 13.0 V on) protects BT1. CB2 is the pod "
                  "breaker: open it before mating or unmating J2.",
                  "PV1 Voc must stay below the U1 PV limit at the coldest expected temperature (75 V class controller; one 100 W panel is about 22 V).",
                  "Same net label = same net on this sheet. Flags with a drawing number continue on that sheet.",
                  "Wire IDs refer to the harness table TC-WIR-100. Battery and pod cables use tinned marine-grade copper.",
              ])
    # ---- PV, J1, CB1
    s.add(elm.Solar().at((0, 8.4)).down().color("black"))
    s.text((0.45, 8.55), "+", size=11, color=C_PV)
    s.text((0.45, 6.25), "−", size=11, color=C_GND)
    s.text((-0.9, 7.7), "PV1", size=10, ha="right")
    s.text((-0.9, 7.25), "100 W, 12 V nominal", size=8, color=C_NOTE, ha="right")
    s.text((-0.9, 6.85), "Voc ≈ 22 V · Isc ≈ 6 A", size=8, color=C_NOTE, ha="right")
    j1 = s.block("J1", "PV connector", (4.2, 7.8), (2.2, 2.4), left=[P("1", "l1"), P("2", "l2")],
                 right=[P("1", "r1"), P("2", "r2")], spec=["MC4 pair"])
    s.poly([(0, 8.4), (0, 9.0), (2.0, 9.0), (2.0, a(j1, "l1")[1]), a(j1, "l1")], C_PV)
    s.poly([(0, 6.4), (0, 5.8), (2.0, 5.8), (2.0, a(j1, "l2")[1]), a(j1, "l2")], C_GND)
    s.text((1.0, 9.3), "W1/W2  PV 4 mm²", size=7.5, color=C_PV, ha="center")
    r1, r2 = a(j1, "r1"), a(j1, "r2")
    for rr, c in ((r1, C_PV), (r2, C_GND)):
        s.poly([rr, (rr[0] + 0.6, rr[1])], c)
        s.add(elm.Switch().at((rr[0] + 0.6, rr[1])).right().to((rr[0] + 2.6, rr[1])).color(c))
    s.add(elm.Line().at((r1[0] + 1.6, r1[1] + 0.3)).to((r2[0] + 1.6, r2[1] + 0.3)).linestyle(":").color(C_NOTE))
    s.text((r1[0] + 1.6, r2[1] - 0.7), "CB1", size=9.5, ha="center")
    s.text((r1[0] + 1.6, r2[1] - 1.12), "2P 10 A ≥100 VDC", size=7.5, color=C_NOTE, ha="center")
    # ---- U1 MPPT
    u1 = s.block("U1", "MPPT solar charge controller", (15.6, 6.6), (7.0, 4.8),
                 left=[P("PV+", "pvp"), P("PV−", "pvm")], right=[P("LOAD+", "loadp"), P("LOAD−", "loadm")],
                 bottom=[P("BAT+", "batp"), P("BAT−", "batm"), P("VE.Direct", "data")],
                 spec=["75 V / 15 A class · LiFePO4 profile · programmable load LVD"])
    s.poly([(r1[0] + 2.6, r1[1]), (9.9, r1[1]), (9.9, a(u1, "pvp")[1]), a(u1, "pvp")], C_PV)
    s.poly([(r2[0] + 2.6, r2[1]), (9.3, r2[1]), (9.3, a(u1, "pvm")[1]), a(u1, "pvm")], C_GND)
    # ---- battery chain
    bp, bm, dt = a(u1, "batp"), a(u1, "batm"), a(u1, "data")
    xb = 10.2
    s.poly([bp, (bp[0], 2.0), (xb, 2.0), (xb, 1.8)], C_PWR)
    s.dot((12.0, 2.0), C_PWR)
    netlabel(s, (12.0, 2.0), "+12V_BUS", C_PWR, ha="left", stub=(0.0, -0.9))
    s.add(elm.Switch().at((xb, 1.8)).down().to((xb, -0.2)).color(C_PWR))
    label2(s, (xb - 0.5, 1.0), "S1", "battery isolator", ha="right")
    s.add(elm.Fuse().at((xb, -0.2)).down().to((xb, -2.2)).color(C_PWR))
    label2(s, (xb - 0.5, -1.0), "F1", "30 A MRBF / MIDI", ha="right")
    s.add(elm.Battery().at((xb, -2.4)).down().to((xb, -4.4)).color("black"))
    s.poly([(xb, -2.2), (xb, -2.4)], C_PWR)
    s.text((xb - 0.6, -3.1), "BT1   LiFePO4 12.8 V 50 Ah", size=10, ha="right")
    s.text((xb - 0.6, -3.55), "640 Wh · internal BMS · 80 % usable", size=8, color=C_NOTE, ha="right")
    s.text((xb - 0.45, -2.35), "+", size=11, color=C_PWR, ha="center")
    s.text((xb - 0.45, -4.45), "−", size=11, color=C_GND, ha="center")
    s.poly([(xb, -4.4), (xb, -5.2), (11.4, -5.2)], C_GND)
    s.add(elm.Resistor().at((11.4, -5.2)).right().to((13.6, -5.2)).color(C_GND))
    label2(s, (12.5, -4.25), "R1", "2 mΩ shunt (Kelvin)", ha="center")
    s.poly([(13.6, -5.2), (bm[0], -5.2), bm], C_GND)
    s.dot((bm[0], -1.6), C_GND)
    s.poly([(bm[0], -1.6), (bm[0] + 0.9, -1.6)], C_GND)
    gnd(s, (bm[0] + 0.9, -1.6), 0.5)
    s.text((bm[0] + 1.3, -2.3), "0V (load side of R1)", size=7.5, color=C_GND)
    s.text((bp[0] - 0.2, 3.0), "W3 10 mm²", size=7.5, color=C_PWR, ha="right")
    s.text((bm[0] + 0.2, -0.5), "W4 10 mm²", size=7.5, color=C_GND)
    netlabel(s, dt, "VE_DIRECT", C_SIG, ha="left", stub=(0.0, -0.8))
    # ---- U2 INA226
    u2 = s.block("U2", "INA226 battery monitor", (12.5, -9.0), (4.8, 3.2),
                 top=[P("IN+", "inp"), P("IN−", "inm")], left=[P("VBUS", "vbus"), P("VS", "vs"), P("GND", "g")],
                 right=[P("SDA", "sda"), P("SCL", "scl")], spec=["±81.92 mV → ±40 A · I²C 0x40"])
    s.poly([(11.6, -5.2), (11.6, -6.0), (a(u2, "inp")[0], -6.0), a(u2, "inp")], C_SIG, lw=1.3)
    s.poly([(13.4, -5.2), (13.4, -6.3), (a(u2, "inm")[0], -6.3), a(u2, "inm")], C_SIG, lw=1.3)
    s.dot((11.6, -5.2), C_SIG)
    s.dot((13.4, -5.2), C_SIG)
    netlabel(s, a(u2, "vbus"), "+12V_BUS", C_PWR, ha="right", stub=(-0.3, 0.0))
    netlabel(s, a(u2, "vs"), "3V3_GW", C_RAIL, ha="right", stub=(-0.3, 0.0))
    g2 = a(u2, "g")
    s.poly([g2, (g2[0] - 0.5, g2[1])], C_GND)
    gnd(s, (g2[0] - 0.5, g2[1]), 0.4)
    netlabel(s, a(u2, "sda"), "I2C_SDA", C_SIG, ha="left", stub=(0.3, 0.0))
    netlabel(s, a(u2, "scl"), "I2C_SCL", C_SIG, ha="left", stub=(0.3, 0.0))
    # ---- pod feed
    lp, lm = a(u1, "loadp"), a(u1, "loadm")
    s.poly([lp, (lp[0] + 0.5, lp[1])], C_PWR)
    s.add(elm.Fuse().at((lp[0] + 0.5, lp[1])).right().to((lp[0] + 2.5, lp[1])).color(C_PWR))
    label2(s, (lp[0] + 1.5, lp[1] - 0.75), "F2", "15 A", ha="center")
    s.poly([(lp[0] + 2.5, lp[1]), (lp[0] + 3.1, lp[1])], C_PWR)
    s.add(elm.Switch().at((lp[0] + 3.1, lp[1])).right().to((lp[0] + 5.1, lp[1])).color(C_PWR))
    label2(s, (lp[0] + 4.1, lp[1] + 1.3), "CB2", "pod breaker 15 A", ha="center")
    j2 = s.block("J2", "Tether connector (surface)", (30.0, 6.0), (3.8, 4.4),
                 left=[P("1  +12V_POD", "p1"), P("2  0V_POD", "p2"), P("3–6  ETH", "eth")],
                 right=[P("tether", "t")], spec=["IP68 · 2 × 2.5 mm² + Cat6"])
    s.poly([(lp[0] + 5.1, lp[1]), (26.4, lp[1]), (26.4, a(j2, "p1")[1]), a(j2, "p1")], C_PWR)
    s.net((lp[0] + 5.4, lp[1]), "+12V_POD", C_PWR)
    s.poly([lm, (25.8, lm[1]), (25.8, a(j2, "p2")[1]), a(j2, "p2")], C_GND)
    s.text((21.0, lm[1] - 0.45), "W5/W6  4 mm²", size=7.5, color=C_NOTE)
    netlabel(s, a(j2, "eth"), "ETH_POD", C_ETH, ha="right", stub=(-0.3, 0.0))
    t = a(j2, "t")
    s.poly([t, (t[0] + 1.0, t[1])], C_PWR, lw=3.4)
    s.offsheet((t[0] + 1.0, t[1]), "TETHER → TC-SCH-102", direction="right", color=C_PWR)
    s.text((t[0] + 2.6, t[1] - 0.8), "W20 hybrid tether, 10 m", size=7.5, color=C_NOTE, ha="center")
    # ---- distribution from +12V_BUS
    netlabel(s, (19.6, 0.4), "+12V_BUS", C_PWR, ha="right", stub=(0.0, 0.0))
    s.add(elm.Fuse().at((19.6, 0.4)).right().to((21.6, 0.4)).color(C_PWR))
    label2(s, (20.6, 1.35), "F3", "3 A", ha="center")
    u3 = s.block("U3", "Buck 12 → 5 V", (25.2, 0.4 - 2.6 / 6), (3.2, 2.6), left=[P("IN+", "inp"), P("IN−", "inm")],
                 right=[P("OUT+", "op"), P("OUT−", "om")], spec=["5 V 3 A · gateway + switch"])
    s.poly([(21.6, 0.4), (a(u3, "inp")[0], 0.4), a(u3, "inp")], C_PWR)
    im = a(u3, "inm")
    s.poly([im, (im[0] - 0.5, im[1])], C_GND)
    gnd(s, (im[0] - 0.5, im[1]), 0.4)
    netlabel(s, (19.6, -4.0), "+12V_BUS", C_PWR, ha="right", stub=(0.0, 0.0))
    s.add(elm.Fuse().at((19.6, -4.0)).right().to((21.6, -4.0)).color(C_PWR))
    label2(s, (20.6, -3.05), "F4", "5 A", ha="center")
    netlabel(s, (21.6, -4.0), "+12V_AUX  uplink router (optional)", C_PWR, ha="left", stub=(0.4, 0.0))
    # ---- U6 gateway, SW1
    u6 = s.block("U6", "Surface gateway", (34.4, -0.4), (4.6, 3.6),
                 left=[P("5V", "v5"), P("GND", "g")], top=[P("USB", "usb"), P("RJ45", "eth")],
                 right=[P("SDA", "sda"), P("SCL", "scl"), P("3V3", "v33")],
                 spec=["Raspberry Pi 4 / 5 (re-used Shoreline node) · VE.Direct-USB cable"])
    op, om = a(u3, "op"), a(u3, "om")
    s.poly([op, (30.0, op[1]), (30.0, a(u6, "v5")[1]), a(u6, "v5")], C_RAIL)
    s.poly([om, (30.6, om[1]), (30.6, a(u6, "g")[1]), a(u6, "g")], C_GND)
    s.net((27.2, op[1]), "+5V", C_RAIL)
    netlabel(s, a(u6, "usb"), "VE_DIRECT", C_SIG, ha="right", stub=(0.0, 0.8))
    netlabel(s, a(u6, "sda"), "I2C_SDA", C_SIG, ha="left", stub=(0.3, 0.0))
    netlabel(s, a(u6, "scl"), "I2C_SCL", C_SIG, ha="left", stub=(0.3, 0.0))
    netlabel(s, a(u6, "v33"), "3V3_GW", C_RAIL, ha="left", stub=(0.3, 0.0))
    sw = s.block("SW1", "Ethernet switch", (43.2, 3.8), (3.8, 3.2), left=[P("P1", "p1"), P("P2", "p2")],
                 right=[P("P3", "p3"), P("P4", "p4")], spec=["unmanaged · 5 V"])
    e6 = a(u6, "eth")
    s.poly([e6, (e6[0], a(sw, "p2")[1]), a(sw, "p2")], C_ETH, lw=2.4)
    netlabel(s, a(sw, "p1"), "ETH_POD", C_ETH, ha="right", stub=(-0.3, 0.0))
    for an, txt in (("p3", "engineering laptop"), ("p4", "uplink router (optional)")):
        p0 = a(sw, an)
        s.poly([p0, (p0[0] + 1.0, p0[1])], C_ETH, lw=2.4)
        s.text((p0[0] + 1.2, p0[1]), txt, size=8, color=C_ETH)
    return s.finish("TC-SCH-101_harbor_surface_power")


def sheet_pod_power():
    s = Sheet("TC-SCH-102", "Harbor (Phase 1): pod power train",
              "Input protection · metered 12 V · switched 19 V compute rail · Jetson Orin Nano", 2, 3,
              notes=[
                  "Q1 gives reverse-polarity protection: drain to the input, source to the load, gate held at 0V through R1. D2 clamps Vgs to 12 V.",
                  "D1 (SMBJ18A) clamps tether transients. Its 18 V standoff sits above the 14.6 V maximum LiFePO4 charge voltage.",
                  "Q2/Q3 form the switched compute rail. JETSON_EN high (from U5 on TC-SCH-103) turns Q3 on, pulling Q2's gate low. "
                  "R6 holds Q3 off while the MCU boots, so the Jetson only starts when the supervisor allows it.",
                  "U1 measures pod input power through R2 (5 mΩ, ±16 A range). U1 sits on the supervisor I²C bus at address 0x40.",
                  "U2 must accept 9-16 V in and deliver a stable 19 V at 3 A or more (buck-boost). Fit it to the pod frame, which is the heat sink.",
                  "The Jetson Orin Nano Developer Kit is powered only from its DC barrel jack (19 V nominal). USB-C on the kit is data only.",
              ])
    j1 = s.block("J1", "Pod penetrator", (0.0, 6.0), (3.6, 3.8),
                 left=[P("tether", "t")], right=[P("1  +12V_POD", "p1"), P("3–6  ETH", "eth"), P("2  0V_POD", "p2")],
                 spec=["WetLink-type penetrator · IP68"])
    t = a(j1, "t")
    s.poly([t, (t[0] - 1.0, t[1])], C_PWR, lw=3.4)
    s.offsheet((t[0] - 1.0, t[1]), "TETHER ← TC-SCH-101", direction="left", color=C_PWR)
    p1, p2 = a(j1, "p1"), a(j1, "p2")
    y = p1[1]
    yg = y - 4.8
    s.poly([p1, (p1[0] + 0.6, y)], C_PWR)
    out = input_protection(s, p1[0] + 0.6, y, yg)
    s.poly([p2, (p2[0] + 0.3, p2[1]), (p2[0] + 0.3, yg), (out[0] + 0.0, yg)], C_GND)
    gnd(s, (p2[0] + 0.3, yg), 0.4)
    e = a(j1, "eth")
    # shunt + INA226
    x0 = out[0]
    s.poly([out, (x0 + 2.2, y)], C_PWR)
    s.add(elm.Resistor().at((x0 + 2.2, y)).right().to((x0 + 4.4, y)).color(C_PWR))
    label2(s, (x0 + 3.3, y + 0.95), "R2", "5 mΩ shunt", ha="center")
    s.dot((x0 + 2.2, y), C_PWR)
    s.dot((x0 + 4.4, y), C_PWR)
    u1 = s.block("U1", "INA226 pod monitor", (x0 - 1.6, y - 8.4), (4.2, 2.6), top=[P("IN+", "inp"), P("IN−", "inm")],
                 left=[P("SDA", "sda"), P("SCL", "scl")], right=[P("VBUS", "vb")], spec=["I²C 0x40 · VS = 3V3_SUP"])
    s.poly([(x0 + 2.2, y), (x0 + 2.2, y - 5.6), (a(u1, "inp")[0], y - 5.6), a(u1, "inp")], C_SIG, lw=1.2)
    s.poly([(x0 + 4.4, y), (x0 + 4.4, y - 5.9), (a(u1, "inm")[0], y - 5.9), a(u1, "inm")], C_SIG, lw=1.2)
    netlabel(s, a(u1, "vb"), "+12V_P", C_PWR, ha="left", stub=(0.3, 0.0))
    netlabel(s, a(u1, "sda"), "I2C_SDA (TC-SCH-103)", C_SIG, ha="right", stub=(-0.3, 0.0))
    netlabel(s, a(u1, "scl"), "I2C_SCL (TC-SCH-103)", C_SIG, ha="right", stub=(-0.3, 0.0))
    xn = x0 + 4.4
    s.poly([(xn, y), (xn + 1.4, y)], C_PWR)
    s.net((xn + 1.05, y), "+12V_P", C_PWR)
    s.dot((xn + 0.9, y), C_PWR)
    s.poly([(xn + 0.9, y), (xn + 0.9, y + 2.9), (xn + 0.3, y + 2.9)], C_PWR)
    s.offsheet((xn + 0.3, y + 2.9), "+12V_P → TC-SCH-103 (U4)", direction="left", color=C_PWR)
    d, ylow = high_side_switch(s, xn + 2.0, y, enable="JETSON_EN ←103")
    s.poly([(xn + 1.4, y), (xn + 2.0, y)], C_PWR)
    u2 = s.block("U2", "DC-DC 12 → 19 V", (d[0] + 4.4, y - 0.7), (3.4, 2.8),
                 left=[P("IN+", "inp"), P("IN−", "inm")], right=[P("OUT+", "op"), P("OUT−", "om")],
                 spec=["buck-boost ≥ 60 W · 9–16 V in"])
    s.poly([d, (a(u2, "inp")[0], d[1]), a(u2, "inp")], C_PWR)
    s.net((d[0] + 0.6, d[1]), "+12V_SW", C_PWR)
    im = a(u2, "inm")
    s.poly([im, (im[0] - 0.5, im[1])], C_GND)
    gnd(s, (im[0] - 0.5, im[1]), 0.4)
    u3 = s.block("U3", "Compute", (a(u2, "op")[0] + 6.4, y - 1.8), (6.6, 4.4),
                 left=[P("DC jack 19 V", "dc"), P("GND", "g"), P("RJ45", "eth")],
                 right=[P("J12-8 TXD", "tx"), P("J12-10 RXD", "rx"), P("J12-6 GND", "g2")],
                 spec=["Jetson Orin Nano Developer Kit", "DC jack 9–20 V (19 V nominal) · 7–25 W modes"])
    op, om = a(u2, "op"), a(u2, "om")
    s.poly([op, (op[0] + 1.0, op[1]), (op[0] + 1.0, a(u3, "dc")[1]), a(u3, "dc")], C_RAIL)
    s.poly([om, (op[0] + 1.6, om[1]), (op[0] + 1.6, a(u3, "g")[1]), a(u3, "g")], C_GND)
    s.net((op[0] + 0.2, op[1]), "+19V", C_RAIL)
    netlabel(s, a(u3, "eth"), "ETH_POD", C_ETH, ha="right", stub=(-0.3, 0.0))
    for an, nm in (("tx", "UART_RX →103"), ("rx", "UART_TX ←103")):
        netlabel(s, a(u3, an), nm, C_SIG, ha="left", stub=(0.3, 0.0))
    g2 = a(u3, "g2")
    s.poly([g2, (g2[0] + 0.5, g2[1])], C_GND)
    gnd(s, (g2[0] + 0.5, g2[1]), 0.4)
    # ETH from J1 drawn as net label
    netlabel(s, e, "ETH_POD", C_ETH, ha="left", stub=(0.3, 0.0), length=0.8)
    return s.finish("TC-SCH-102_harbor_pod_power")


def sheet_pod_supervisor():
    s = Sheet("TC-SCH-103", "Harbor (Phase 1): pod supervisor and sensors",
              "RP2040 supervisor · climate and depth sensing · leak detection · Jetson link", 3, 3,
              notes=[
                  "U4 is always on, so the supervisor keeps running when the compute rail is switched off.",
                  "I²C map: U1 INA226 0x40 (TC-SCH-102), U6 BME280 0x77 (SDO tied high), U7 MS5837-30BA 0x76. Pull-ups R7/R8 sit here only.",
                  "Leak inputs read about 3.3 V when dry. A wetted probe pulls the input below 1.5 V (about 0.8 V with 20 kΩ of seawater). "
                  "R9/R11 limit current into the pads; C1/C2 filter noise.",
                  "On a leak, over-temperature (pod air > 50 °C) or low input voltage, U5 sends a shutdown request over UART, waits up to 60 s, "
                  "then drives JETSON_EN low.",
                  "UART is 3.3 V on both ends. Cross TX/RX: U5 GP0 to Jetson J12 pin 10 (RXD), U5 GP1 to J12 pin 8 (TXD). Common 0V on J12 pin 6.",
                  "U7 is outside the pressure hull. Its cable passes a dedicated penetrator; the sensor reads water depth for mooring diagnostics.",
              ])
    u4 = s.block("U4", "Buck 12 → 5 V (always on)", (0.0, 4.0), (3.4, 2.6), left=[P("IN+", "inp"), P("IN−", "inm")],
                 right=[P("OUT+", "op"), P("OUT−", "om")], spec=["5 V 1 A"])
    ip = a(u4, "inp")
    s.poly([ip, (ip[0] - 0.8, ip[1])], C_PWR)
    s.offsheet((ip[0] - 0.8, ip[1]), "+12V_P ← TC-SCH-102", direction="left", color=C_PWR)
    im = a(u4, "inm")
    s.poly([im, (im[0] - 0.5, im[1])], C_GND)
    gnd(s, (im[0] - 0.5, im[1]), 0.4)
    u5 = s.block("U5", "Supervisor MCU", (9.0, 3.4), (5.2, 6.8),
                 left=[P("VSYS", "vsys", "39"), P("GND", "gnd", "38"), P("3V3(OUT)", "v33", "36")],
                 right=[P("GP0 TX", "tx", "1"), P("GP1 RX", "rx", "2"), P("GP4 SDA", "sda", "6"), P("GP5 SCL", "scl", "7"),
                        P("GP15", "en", "20"), P("GP26 ADC0", "lk1", "31"), P("GP27 ADC1", "lk2", "32"), P("GP16", "led", "21")],
                 spec=["Raspberry Pi Pico (RP2040) · hardware watchdog"])
    op, om = a(u4, "op"), a(u4, "om")
    s.poly([op, (4.4, op[1]), (4.4, a(u5, "vsys")[1]), a(u5, "vsys")], C_RAIL)
    s.poly([om, (5.0, om[1]), (5.0, a(u5, "gnd")[1]), a(u5, "gnd")], C_GND)
    s.net((2.4, op[1]), "+5V_SUP", C_RAIL)
    netlabel(s, a(u5, "v33"), "3V3_SUP", C_RAIL, ha="right", stub=(-0.3, 0.0))
    for an, nm in (("tx", "UART_TX"), ("rx", "UART_RX"), ("sda", "I2C_SDA"), ("scl", "I2C_SCL"), ("en", "JETSON_EN"),
                   ("lk1", "LEAK1"), ("lk2", "LEAK2"), ("led", "STATUS_LED")):
        netlabel(s, a(u5, an), nm, C_SIG, ha="left", stub=(0.3, 0.0))
    # I2C bus and devices
    xb, ysda, yscl = 20.0, 6.6, 5.8
    i2c_bus(s, xb, ysda, yscl, 16.4, pullups=(("R7", "4.7 k"), ("R8", "4.7 k")))
    devs = [("U6", "BME280", "pod air T / RH / P · 0x77", 25.0), ("U7", "MS5837-30BA", "external depth · 0x76", 31.0)]
    for ref, nm, spec, xx in devs:
        drop(s, xx, ysda, yscl, 3.95)
        s.block(ref, nm, (xx + 0.6, 2.6), (3.6, 1.6), top=[P("SDA", "sda"), P("SCL", "scl")], spec=[spec])
    s.add(elm.Line().at((36.4, yscl - 0.3)).to((36.4, ysda + 0.3)).color(C_SIG).linewidth(3.2))
    s.offsheet((36.4, (ysda + yscl) / 2), "I²C → U1 INA226 (TC-SCH-102)", direction="right", color=C_SIG)
    # leak inputs
    leak_input(s, 22.0, -2.6, ("R9", "10 k"), ("C1", "100 nF"), ("R10", "100 k"), "LEAK1", "LK1")
    leak_input(s, 32.0, -2.6, ("R11", "10 k"), ("C2", "100 nF"), ("R12", "100 k"), "LEAK2", "LK2")
    # Jetson UART, enable, status LED
    jh = s.block("J12", "Jetson 40-pin header (partial)", (4.0, -6.8), (4.6, 2.6),
                 right=[P("8  UART1_TXD", "p8", "8"), P("10 UART1_RXD", "p10", "10"), P("6  GND", "p6", "6")],
                 spec=["on U3 (TC-SCH-102)"])
    netlabel(s, a(jh, "p8"), "UART_RX", C_SIG, ha="left", stub=(0.3, 0.0))
    netlabel(s, a(jh, "p10"), "UART_TX", C_SIG, ha="left", stub=(0.3, 0.0))
    g6 = a(jh, "p6")
    s.poly([g6, (g6[0] + 0.6, g6[1])], C_GND)
    gnd(s, (g6[0] + 0.6, g6[1]), 0.4)
    s.text((14.6, -6.2), "JETSON_EN", size=8, color=C_SIG, ha="right")
    s.poly([(14.8, -6.2), (16.2, -6.2)], C_SIG, lw=1.3)
    s.offsheet((16.2, -6.2), "JETSON_EN → TC-SCH-102 (R5)", direction="right", color=C_SIG)
    led_indicator(s, 30.0, -6.6, ref_r=("R13", "1 k"))
    return s.finish("TC-SCH-103_harbor_pod_supervisor")


if __name__ == "__main__":
    print(sheet_surface())
    print(sheet_pod_power())
    print(sheet_pod_supervisor())
