"""Shoreline (Phase 0) schematics: TC-SCH-001 power path, TC-SCH-002 measurement and network.

SPDX-License-Identifier: CERN-OHL-P-2.0
"""
import schemdraw.elements as elm

from tcdraw import C_ETH, C_GND, C_NOTE, C_PV, C_PWR, C_RAIL, C_SIG, P, Sheet


def a(ic, name):
    return tuple(ic.absanchors[name])


def sheet_power():
    s = Sheet("TC-SCH-001", "Shoreline (Phase 0): power path",
              "20 W PV · 12 V 7 Ah SLA · INA219 high-side sense · 5 V compute rail", 1, 2,
              notes=[
                  "Connect in this order: battery to controller (F1 fitted last), then the panel, then the loads. Disconnect in reverse order.",
                  "F1 is a 5 A blade fuse in an inline holder within 150 mm of BT1 positive. It protects W3 from battery short-circuit current.",
                  "0V is taken from U1 LOAD- only. Never bond 0V to BT1- anywhere else: many PWM controllers switch the negative "
                  "load terminal, and a second path defeats the low-voltage disconnect (LVD).",
                  "Set U1 battery type to SEALED / AGM. Typical LVD is about 11.1 V with reconnect near 12.6 V; check the controller manual.",
                  "U2 is in series with the +12 V load feed: 0.1 ohm shunt, 3.2 A full scale, 26 V maximum. It drops 0.15 V at 1.5 A.",
                  "Adjust U3 to 5.1 V under load before U4 is connected. Use a USB-C lead rated for 3 A.",
                  "SW1 is fed from +5V by default. If its adapter is 9-12 V, feed it from +12V_MEAS instead so it is still measured.",
                  "Wire IDs (W1...) refer to the harness table TC-WIR-000. Conductor sizes are minimums for runs up to 2 m.",
              ])
    # ---------------- PV1 + J1
    s.add(elm.Solar().at((0, 8.0)).down().color("black"))
    s.text((0.45, 8.15), "+", size=11, color=C_PV)
    s.text((0.45, 5.85), "−", size=11, color=C_GND)
    s.text((-0.9, 7.25), "PV1", size=10, ha="right")
    s.text((-0.9, 6.80), "20 W, 12 V nominal", size=8, color=C_NOTE, ha="right")
    s.text((-0.9, 6.40), "Vmp ≈ 18 V · Isc ≈ 1.2 A", size=8, color=C_NOTE, ha="right")
    j1 = s.block("J1", "PV connector", (4.5, 7.4), (2.2, 2.4), left=[P("1", "l1"), P("2", "l2")],
                 right=[P("1", "r1"), P("2", "r2")], spec=["MC4 pair (or terminal)"])
    s.poly([(0, 8.0), (0, 8.6), (2.2, 8.6), (2.2, a(j1, "l1")[1]), a(j1, "l1")], C_PV)
    s.poly([(0, 6.0), (0, 5.4), (2.2, 5.4), (2.2, a(j1, "l2")[1]), a(j1, "l2")], C_GND)
    s.text((1.1, 8.85), "W1 PV+ 1.5 mm²", size=7.5, color=C_PV, ha="center")
    s.text((1.1, 5.1), "W2 PV− 1.5 mm²", size=7.5, color=C_GND, ha="center")
    # ---------------- U1 controller
    u1 = s.block("U1", "Solar charge controller", (12.0, 6.4), (5.2, 4.8),
                 left=[P("PV+", "pvp"), P("PV−", "pvm")], right=[P("LOAD+", "loadp"), P("LOAD−", "loadm")],
                 bottom=[P("BAT+", "batp"), P("BAT−", "batm")],
                 spec=["12 V · 10 A · PWM or MPPT · LVD on LOAD output"])
    r1, r2 = a(j1, "r1"), a(j1, "r2")
    s.poly([r1, (7.5, r1[1]), (7.5, a(u1, "pvp")[1]), a(u1, "pvp")], C_PV)
    s.poly([r2, (6.9, r2[1]), (6.9, a(u1, "pvm")[1]), a(u1, "pvm")], C_GND)
    # ---------------- battery + fuse
    bp, bm = a(u1, "batp"), a(u1, "batm")
    s.poly([bp, (bp[0], bp[1] - 0.3)], C_PWR)
    s.add(elm.Fuse().at((bp[0], bp[1] - 0.3)).down().to((bp[0], 0.9)).color(C_PWR))
    s.text((bp[0] - 0.45, 2.1), "F1", size=10, ha="right")
    s.text((bp[0] - 0.45, 1.68), "5 A blade", size=8, color=C_NOTE, ha="right")
    s.poly([(bp[0], 0.9), (bp[0], 0.0)], C_PWR)
    s.add(elm.Battery().at((bp[0], 0.0)).to((bm[0], 0.0)).color("black"))
    s.poly([(bm[0], 0.0), bm], C_GND)
    s.text((bp[0] + 0.2, -0.42), "+", size=11, color=C_PWR, ha="center")
    s.text((bm[0] - 0.2, -0.42), "−", size=11, color=C_GND, ha="center")
    s.text(((bp[0] + bm[0]) / 2, -0.9), "BT1   12 V 7 Ah SLA (AGM)", size=10, ha="center")
    s.text(((bp[0] + bm[0]) / 2, -1.35), "84 Wh nominal · plan on 50 % depth of discharge", size=8, color=C_NOTE, ha="center")
    s.text((bp[0] - 0.25, 3.15), "W3 1.5 mm²", size=7.5, color=C_PWR, ha="right")
    s.text((bm[0] + 0.25, 1.9), "W4 1.5 mm²", size=7.5, color=C_GND)
    s.tp((bp[0], 0.55), "TP1", C_PWR, side="left", txt="BAT+ (fused)")
    # ---------------- U2 INA219
    u2 = s.block("U2", "INA219 current / voltage sensor", (22.4, 8.2), (6.4, 3.0),
                 left=[P("VIN+", "vinp")], right=[P("VIN−", "vinm")],
                 bottom=[P("VCC", "vcc"), P("GND", "gnd"), P("SCL", "scl"), P("SDA", "sda")],
                 spec=["0.1 Ω shunt · ±3.2 A · 26 V max · I²C 0x40"])
    lp = a(u1, "loadp")
    s.poly([lp, (16.6, lp[1]), (16.6, a(u2, "vinp")[1]), a(u2, "vinp")], C_PWR)
    s.net((16.8, a(u2, "vinp")[1]), "+12V_LOAD", C_PWR)
    s.tp((17.6, a(u2, "vinp")[1]), "TP2", C_PWR, side="down")
    s.text((15.25, lp[1] - 0.45), "W5 1.0 mm²", size=7.5, color=C_PWR)
    for an, c in (("vcc", C_RAIL), ("gnd", C_GND), ("scl", C_SIG), ("sda", C_SIG)):
        p0 = a(u2, an)
        s.poly([p0, (p0[0], 5.35)], c, lw=1.3)
    s.poly([(a(u2, "vcc")[0] - 0.4, 5.35), (a(u2, "sda")[0] + 0.4, 5.35)], C_SIG, lw=3.4)
    s.text((22.4, 4.95), "to TC-SCH-002: 3V3, 0V, I2C_SCL, I2C_SDA", size=7.5, color=C_SIG, ha="center")
    # ---------------- U3 buck
    u3 = s.block("U3", "Buck converter 12 → 5 V", (31.0, 6.4), (3.8, 3.6),
                 left=[P("IN+", "inp"), P("IN−", "inm")], right=[P("OUT+", "outp"), P("OUT−", "outm")],
                 spec=["3 A · set 5.1 V · η ≈ 88 %"])
    vm = a(u2, "vinm")
    s.poly([vm, (27.6, vm[1]), (27.6, a(u3, "inp")[1]), a(u3, "inp")], C_PWR)
    s.net((26.3, vm[1]), "+12V_MEAS", C_PWR)
    s.tp((27.6, (vm[1] + a(u3, "inp")[1]) / 2), "TP3", C_PWR, side="left")
    s.text((27.75, (vm[1] + a(u3, "inp")[1]) / 2 + 0.3), "W12", size=7.5, color=C_PWR)
    # ---------------- 0 V
    lm, im = a(u1, "loadm"), a(u3, "inm")
    s.poly([lm, (16.0, lm[1]), (16.0, 4.0), (28.2, 4.0), (28.2, im[1]), im], C_GND)
    s.text((16.3, 4.4), "W6 1.0 mm²", size=7.5, color=C_GND)
    s.dot((18.0, 4.0), C_GND)
    s.poly([(18.0, 4.0), (18.0, 3.2)], C_GND)
    s.ground((18.0, 3.2), label="")
    s.text((18.5, 2.75), "0V reference: U1 LOAD− only (note 3)", size=7.5, color=C_GND)
    s.tp((26.6, 4.0), "TP5", C_GND, side="down", txt="0V")
    # ---------------- U4 compute + SW1
    u4 = s.block("U4", "Compute module", (41.0, 7.4), (5.0, 3.0),
                 left=[P("5V (USB-C)", "v5"), P("GND", "g")], bottom=[P("RJ45", "eth")], right=[P("J8", "hdr")],
                 spec=["Raspberry Pi 4 / 5 · tidecore node agent"])
    op, om = a(u3, "outp"), a(u3, "outm")
    s.poly([op, (36.2, op[1]), (36.2, a(u4, "v5")[1]), a(u4, "v5")], C_RAIL)
    s.poly([om, (37.0, om[1]), (37.0, a(u4, "g")[1]), a(u4, "g")], C_GND)
    s.net((33.9, op[1]), "+5V", C_RAIL)
    s.tp((37.2, a(u4, "v5")[1]), "TP4", C_RAIL, side="up")
    s.text((36.0, a(u4, "v5")[1] + 0.3), "W7 USB-C 3 A", size=7.5, color=C_RAIL, ha="right")
    hd = a(u4, "hdr")
    s.poly([hd, (hd[0] + 0.7, hd[1])], C_SIG, lw=1.3)
    s.offsheet((hd[0] + 0.7, hd[1]), "J8 → TC-SCH-002", direction="right", color=C_SIG)
    sw = s.block("SW1", "Ethernet switch", (41.0, 1.6), (5.0, 2.6), top=[P("P1", "p1")],
                 left=[P("DC+", "dcp"), P("DC−", "dcm")], right=[P("P2", "p2"), P("P3–P5", "p3")],
                 spec=["5-port unmanaged · 5 V or 12 V input (note 7)"])
    s.poly([a(u4, "eth"), a(sw, "p1")], C_ETH, lw=2.4)
    s.text((41.3, 4.6), "W10 Cat6", size=7.5, color=C_ETH)
    dp, dm = a(sw, "dcp"), a(sw, "dcm")
    s.poly([dp, (dp[0] - 0.8, dp[1])], C_RAIL)
    s.offsheet((dp[0] - 0.8, dp[1]), "+5V", direction="left", color=C_RAIL)
    s.text((dp[0] - 0.4, dp[1] + 0.38), "W8", size=7.5, color=C_RAIL, ha="center")
    s.poly([dm, (dm[0] - 0.8, dm[1]), (dm[0] - 0.8, dm[1] - 0.6)], C_GND)
    s.ground((dm[0] - 0.8, dm[1] - 0.6), label="")
    for an, txt in (("p2", "engineering laptop"), ("p3", "spare (future nodes)")):
        p0 = a(sw, an)
        s.poly([p0, (p0[0] + 1.0, p0[1])], C_ETH, lw=2.4)
        s.text((p0[0] + 1.2, p0[1]), txt, size=8, color=C_ETH)
    return s.finish("TC-SCH-001_shoreline_power_path")


def sheet_signal():
    s = Sheet("TC-SCH-002", "Shoreline (Phase 0): measurement and network",
              "INA219 to Raspberry Pi I²C · telemetry over Ethernet", 2, 2,
              notes=[
                  "The INA219 logic runs from the Pi 3V3 rail (J8 pin 1) so the I²C levels match the Pi. Do not power VCC from 5 V.",
                  "Most INA219 breakouts carry 10 k pull-ups to VCC on SDA and SCL, and the Pi adds 1.8 k pull-ups on GPIO2/3. "
                  "Leave both fitted: the parallel value (about 1.5 k) is fine at 100 kHz.",
                  "With A0 and A1 left at GND the address is 0x40. Check with: i2cdetect -y 1.",
                  "Enable I²C on the Pi with: sudo raspi-config nonint do_i2c 0. The node agent samples the sensor every 2 s.",
                  "The node agent serves http://<node-ip>:8080/telemetry and /health. Give U4 a static IP or a DHCP reservation.",
                  "Keep I²C leads under 30 cm. The shunt carries the load current; the logic wires never do.",
              ])
    u2 = s.block("U2", "INA219 module", (3.0, 4.0), (4.2, 4.0),
                 left=[P("VIN+", "vinp"), P("VIN−", "vinm")],
                 right=[P("VCC", "vcc"), P("GND", "gnd"), P("SCL", "scl"), P("SDA", "sda")],
                 bottom=[P("A0", "a0"), P("A1", "a1")],
                 spec=["shunt between VIN+ and VIN− · 10 k pull-ups on board"])
    for an, nm in (("vinp", "+12V_LOAD"), ("vinm", "+12V_MEAS")):
        p0 = a(u2, an)
        s.poly([p0, (p0[0] - 0.8, p0[1])], C_PWR)
        s.offsheet((p0[0] - 0.8, p0[1]), nm, direction="left", color=C_PWR)
    s.text((-2.4, 2.3), "from TC-SCH-001", size=7.5, color=C_NOTE, ha="center")
    for an in ("a0", "a1"):
        p0 = a(u2, an)
        s.poly([p0, (p0[0], p0[1] - 0.6)], C_GND, lw=1.3)
        s.add(elm.Ground().at((p0[0], p0[1] - 0.6)).theta(0).color(C_GND))
    s.text((3.0, -0.95), "A0 = A1 = GND → address 0x40", size=8, color=C_NOTE, ha="center")
    hdr = s.block("J8", "Raspberry Pi 40-pin header (partial)", (15.0, 4.0), (5.0, 4.0),
                  left=[P("3V3", "p1", "1"), P("GND", "p6", "6"), P("GPIO3 / SCL1", "p5", "5"), P("GPIO2 / SDA1", "p3", "3")],
                  right=[P("GPIO17", "p11", "11"), P("GPIO27", "p13", "13")],
                  spec=["on U4 compute module"])
    xs = {"vcc": 8.2, "gnd": 8.9, "scl": 9.6, "sda": 10.3}
    for src, dst, c in (("vcc", "p1", C_RAIL), ("gnd", "p6", C_GND), ("scl", "p5", C_SIG), ("sda", "p3", C_SIG)):
        p0, p1 = a(u2, src), a(hdr, dst)
        xm = xs[src]
        s.poly([p0, (xm, p0[1]), (xm, p1[1]), p1], c, lw=1.6)
    s.text((9.25, 6.75), "W11  4-way jumper, ≤ 30 cm", size=7.5, color=C_SIG, ha="center")
    for an in ("p11", "p13"):
        p0 = a(hdr, an)
        s.poly([p0, (p0[0] + 0.8, p0[1])], C_SIG, lw=1.2)
        s.add(elm.Dot(open=True, radius=0.11).at((p0[0] + 0.8, p0[1])).color(C_SIG))
    s.text((15.0, 0.9), "GPIO17 / GPIO27 spare: AUX_EN and STATUS for the TC-PWR-01 board (TC-SCH-901)", size=7.5, color=C_NOTE, ha="center")
    # network
    u4 = s.block("U4", "Compute module", (28.5, 4.4), (3.8, 2.4), left=[P("RJ45", "eth")], right=[P("5V (USB-C)", "pwr")],
                 spec=["tidecore node agent · :8080/telemetry"])
    sw = s.block("SW1", "Ethernet switch", (28.5, -1.6), (3.8, 2.4), top=[P("P1", "p1")], left=[P("P2", "p2")],
                 right=[P("P3", "p3")], spec=["unmanaged, 5 ports"])
    e = a(u4, "eth")
    s.poly([e, (e[0] - 0.9, e[1]), (e[0] - 0.9, 1.6), (a(sw, "p1")[0], 1.6), a(sw, "p1")], C_ETH, lw=2.4)
    s.text((e[0] - 1.1, 2.9), "W10 Cat6", size=7.5, color=C_ETH, ha="right")
    p2 = a(sw, "p2")
    pc = s.block("PC1", "Engineering laptop", (p2[0] - 4.2, p2[1]), (3.0, 1.4), right=[P("ETH", "e")],
                 spec=["curl :8080/telemetry"])
    s.poly([a(pc, "e"), p2], C_ETH, lw=2.4)
    s.text(((a(pc, "e")[0] + p2[0]) / 2, p2[1] + 0.35), "W9 patch", size=7.5, color=C_ETH, ha="center")
    p3 = a(sw, "p3")
    s.poly([p3, (p3[0] + 1.1, p3[1])], C_ETH, lw=2.4)
    s.text((p3[0] + 1.3, p3[1]), "next node", size=8, color=C_ETH)
    pw = a(u4, "pwr")
    s.poly([pw, (pw[0] + 0.8, pw[1])], C_RAIL)
    s.offsheet((pw[0] + 0.8, pw[1]), "+5V", direction="right", color=C_RAIL)
    return s.finish("TC-SCH-002_shoreline_measurement_network")


if __name__ == "__main__":
    print(sheet_power())
    print(sheet_signal())
