"""TC-SCH-901: TC-PWR-01 reference power and monitor board (component level).

The open Shoreline board: input fuse, reverse-polarity and transient protection,
INA219 high-side monitor, 12 -> 5 V buck module header, switched 12 V AUX output.

SPDX-License-Identifier: CERN-OHL-P-2.0
"""
import schemdraw.elements as elm

from circuits import gnd, high_side_switch, input_protection, label2, led_indicator, netlabel
from tcdraw import C_GND, C_PWR, C_RAIL, C_SIG, P, Sheet


def a(ic, name):
    return tuple(ic.absanchors[name])


def sheet_pwr01():
    s = Sheet("TC-SCH-901", "TC-PWR-01 power and monitor board",
              "Protected 12 V input · INA219 monitor · 5 V buck header · switched 12 V AUX", 1, 1,
              notes=[
                  "TC-PWR-01 is the open Shoreline power board. It replaces the inline fuse holder and the INA219 breakout of the bench kit. "
                  "Reference designators match TC-BOM-901; this sheet shows pin names only.",
                  "Q1 (AO4407A) blocks reverse polarity: drain to the input, source to the load. R1 holds the gate at 0V and D2 limits Vgs to 12 V. "
                  "D1 (SMBJ18A) clamps input transients.",
                  "R2 is 0.1 Ω, 1 %, rated 3 W or more: ±3.2 A full scale at PGA /8. At the 5 A fuse rating it dissipates 2.5 W, so give it wide copper.",
                  "U1 answers at I²C address 0x40 (A0 = A1 = 0V). VS comes from the Pi 3V3 (J5 pin 1), so logic levels match. "
                  "There are no pull-ups on this board: the Pi has 1.8 k on SDA and SCL.",
                  "J2 takes an off-the-shelf 12 → 5 V, 3 A buck module set to 5.1 V. J3 feeds the Pi through a USB-C pigtail rated for 3 A.",
                  "AUX_EN (GPIO17) high turns Q3 on, which turns Q2 on. R6 holds the AUX output off while the Pi boots. STATUS (GPIO27) drives D4.",
                  "Input range 9-15 V: 12 V SLA or 12.8 V LiFePO4.",
              ])
    j1 = s.block("J1", "Input", (0.0, 6.0), (3.0, 2.4), right=[P("1  +12V", "p"), P("2  0V", "g")],
                 spec=["5.08 mm terminal"])
    p, g = a(j1, "p"), a(j1, "g")
    y = p[1]
    yg = y - 4.8
    s.poly([p, (p[0] + 0.6, y)], C_PWR)
    zx, _ = input_protection(s, p[0] + 0.6, y, yg, fuse=("F1", "5 A fast"), tvs=("D1", "SMBJ18A"),
                             q=("Q1", "AO4407A"), rg=("R1", "10 k"), dz=("D2", "BZX84C12"))
    s.poly([g, (g[0] + 0.3, g[1]), (g[0] + 0.3, yg), (zx, yg)], C_GND)
    gnd(s, (g[0] + 0.3, yg), 0.4)
    s.tp((4.4, yg), "TP5", C_GND, side="down", txt="0V")
    s.net((zx + 0.35, y), "+12V_P", C_PWR)
    # shunt and monitor
    s.poly([(zx, y), (zx + 2.4, y)], C_PWR)
    s.add(elm.Resistor().at((zx + 2.4, y)).right().to((zx + 4.6, y)).color(C_PWR))
    label2(s, (zx + 3.5, y + 0.95), "R2", "0.1 Ω 1 % ≥ 3 W", ha="center")
    s.dot((zx + 2.4, y), C_PWR)
    s.dot((zx + 4.6, y), C_PWR)
    u1 = s.block("U1", "INA219BIDR", (zx + 3.5, y - 9.2), (6.6, 3.0), top=[P("IN+", "inp"), P("IN−", "inm")],
                 left=[P("VS", "vs"), P("GND", "g")], right=[P("SDA", "sda"), P("SCL", "scl"), P("A0", "a0"), P("A1", "a1")],
                 spec=["I²C address 0x40 (A0 = A1 = 0V) · ±3.2 A with R2"])
    s.poly([(zx + 2.4, y), a(u1, "inp")], C_SIG, lw=1.2)
    s.poly([(zx + 4.6, y), a(u1, "inm")], C_SIG, lw=1.2)
    vs = a(u1, "vs")
    s.poly([vs, (zx - 2.8, vs[1])], C_RAIL, lw=1.3)
    netlabel(s, (zx - 2.8, vs[1]), "3V3", C_RAIL, ha="right", length=0.6)
    s.dot((zx - 1.8, vs[1]), C_RAIL)
    s.add(elm.Capacitor().at((zx - 1.8, vs[1])).down().to((zx - 1.8, vs[1] - 2.0)).color(C_RAIL))
    label2(s, (zx - 2.25, vs[1] - 0.8), "C3", "100 nF", ha="right")
    gnd(s, (zx - 1.8, vs[1] - 2.0), 0.3)
    gu = a(u1, "g")
    s.poly([gu, (gu[0] - 0.4, gu[1])], C_GND)
    gnd(s, (gu[0] - 0.4, gu[1]), 0.4)
    netlabel(s, a(u1, "sda"), "SDA", C_SIG, ha="left", stub=(0.3, 0.0))
    netlabel(s, a(u1, "scl"), "SCL", C_SIG, ha="left", stub=(0.3, 0.0))
    a0, a1 = a(u1, "a0"), a(u1, "a1")
    s.poly([a0, (a0[0] + 0.5, a0[1]), (a0[0] + 0.5, a1[1])], C_GND, lw=1.3)
    s.poly([a1, (a1[0] + 0.5, a1[1])], C_GND, lw=1.3)
    s.dot((a0[0] + 0.5, a1[1]), C_GND)
    gnd(s, (a0[0] + 0.5, a1[1]), 0.4)
    # bulk capacitance on the measured rail
    xb = zx + 13.2
    s.poly([(zx + 4.6, y), (xb, y)], C_PWR)
    s.net((zx + 4.9, y), "+12V_MEAS", C_PWR)
    for xc, ref, val in ((zx + 6.6, "C1", "470 µF 35 V"), (zx + 9.4, "C2", "100 nF 50 V")):
        s.dot((xc, y), C_PWR)
        s.add(elm.Capacitor().at((xc, y)).down().to((xc, y - 2.0)).color(C_PWR))
        label2(s, (xc + 0.45, y - 0.8), ref, val)
        gnd(s, (xc, y - 2.0), 0.3)
    s.tp((zx + 11.4, y), "TP1", C_PWR, side="up", txt="+12V_MEAS")
    # 5 V buck module header
    s.dot((xb, y), C_PWR)
    j2 = s.block("J2", "Buck module header", (zx + 16.2, y + 5.6), (3.4, 2.4), left=[P("VIN", "vin")],
                 right=[P("VOUT", "vout")], bottom=[P("GND", "g")], spec=["12 → 5 V 3 A module · set 5.1 V"])
    s.poly([(xb, y), (xb, a(j2, "vin")[1]), a(j2, "vin")], C_PWR)
    gnd(s, a(j2, "g"), 0.3)
    vo = a(j2, "vout")
    j3 = s.block("J3", "5 V output", (zx + 26.0, vo[1] - 2.0 / 6), (3.0, 2.0), left=[P("1  +5V", "p"), P("2  0V", "g")],
                 spec=["5.08 mm · USB-C pigtail"])
    s.poly([vo, a(j3, "p")], C_RAIL)
    g3 = a(j3, "g")
    s.poly([g3, (g3[0] - 0.4, g3[1])], C_GND)
    gnd(s, (g3[0] - 0.4, g3[1]), 0.3)
    s.tp((vo[0] + 1.0, vo[1]), "TP2", C_RAIL, side="up", txt="+5V")
    xl = vo[0] + 2.4
    s.dot((xl, vo[1]), C_RAIL)
    s.add(elm.Resistor().at((xl, vo[1])).down().to((xl, vo[1] - 1.6)).color(C_RAIL))
    label2(s, (xl + 0.45, vo[1] - 0.6), "R7", "2.2 k")
    s.add(elm.LED().at((xl, vo[1] - 1.6)).down().to((xl, vo[1] - 3.0)).color(C_RAIL))
    label2(s, (xl + 0.95, vo[1] - 2.2), "D3", "green, PWR")
    gnd(s, (xl, vo[1] - 3.0), 0.3)
    s.net((xl + 0.35, vo[1]), "+5V", C_RAIL)
    # switched AUX output
    xs = zx + 15.6
    s.poly([(xb, y), (xs, y)], C_PWR)
    d, _ = high_side_switch(s, xs, y, q=("Q2", "AO4407A"), r_gs=("R3", "100 k"), r_gc=("R4", "10 k"),
                            qn=("Q3", "MMBT3904"), r_b=("R5", "4.7 k"), r_pd=("R6", "100 k"), enable="AUX_EN")
    j4 = s.block("J4", "AUX output", (d[0] + 6.4, y - 2.0 / 6), (3.0, 2.0), left=[P("1  AUX+", "p"), P("2  0V", "g")],
                 spec=["5.08 mm · switched 12 V"])
    s.poly([d, a(j4, "p")], C_PWR)
    s.net((d[0] + 0.3, d[1]), "+12V_AUX", C_PWR)
    s.tp((d[0] + 2.6, y), "TP3", C_PWR, side="up", txt="AUX")
    g4 = a(j4, "g")
    s.poly([g4, (g4[0] - 0.4, g4[1])], C_GND)
    gnd(s, (g4[0] - 0.4, g4[1]), 0.3)
    # Raspberry Pi header
    j5 = s.block("J5", "Pi header (6-way cable)", (d[0] + 6.8, y - 9.0), (4.4, 4.2),
                 left=[P("1  3V3", "v33"), P("3  SDA", "sda"), P("5  SCL", "scl"), P("11 GPIO17", "g17"),
                       P("13 GPIO27", "g27"), P("6  GND", "g")],
                 spec=["2.54 mm · to Pi pins 1, 3, 5, 6, 11, 13"])
    for an, nm, c in (("v33", "3V3", C_RAIL), ("sda", "SDA", C_SIG), ("scl", "SCL", C_SIG),
                      ("g17", "AUX_EN", C_SIG), ("g27", "STATUS", C_SIG)):
        netlabel(s, a(j5, an), nm, c, ha="right", stub=(-0.3, 0.0))
    g5 = a(j5, "g")
    s.poly([g5, (g5[0] - 0.5, g5[1])], C_GND)
    gnd(s, (g5[0] - 0.5, g5[1]), 0.4)
    # status LED
    led_indicator(s, 1.2, yg - 4.4, ref_r=("R8", "680"), ref_d=("D4", "green, STATUS"), net="STATUS")
    return s.finish("TC-SCH-901_tc-pwr-01_board")


if __name__ == "__main__":
    print(sheet_pwr01())
