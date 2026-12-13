"""Reusable component-level sub-circuits for TideCore sheets.

All geometry is in schemdraw drawing units. Each helper returns the points that
the calling sheet needs to continue wiring.

SPDX-License-Identifier: CERN-OHL-P-2.0
"""
import schemdraw.elements as elm

from tcdraw import C_GND, C_NOTE, C_PWR, C_RAIL, C_SIG


def pt(e, name):
    return tuple(e.absanchors[name])


def label2(s, xy, ref, val, ha="left", color="black"):
    """reference designator + value, stacked"""
    s.text(xy, ref, size=9, ha=ha, color=color)
    s.text((xy[0], xy[1] - 0.42), val, size=7.5, color=C_NOTE, ha=ha)


def netlabel(s, xy, name, color=C_SIG, ha="left", stub=(0.0, 0.0), length=1.0):
    """local net label: optional stub, a short line, then the net name on the same baseline.
    The same name means the same net on this sheet."""
    end = (xy[0] + stub[0], xy[1] + stub[1])
    if stub != (0.0, 0.0):
        s.add(elm.Line().at(xy).to(end).color(color).linewidth(1.3))
    dx = 1 if ha == "left" else -1
    tip = (end[0] + dx * length, end[1])
    s.add(elm.Line().at(end).to(tip).color(color).linewidth(1.3))
    s.text((tip[0] + dx * 0.15, tip[1]), name, size=8, color=color, ha=ha, va="center")
    return tip


def gnd(s, xy, stub=0.5, color=C_GND):
    s.add(elm.Line().at(xy).to((xy[0], xy[1] - stub)).color(color).linewidth(1.4))
    s.add(elm.Ground().at((xy[0], xy[1] - stub)).theta(0).color(color))


def rail(s, xy, name, color=C_RAIL, stub=0.5):
    """supply symbol: short stub up to a bar with the rail name"""
    top = (xy[0], xy[1] + stub)
    s.add(elm.Line().at(xy).to(top).color(color).linewidth(1.4))
    s.add(elm.Line().at((top[0] - 0.4, top[1])).to((top[0] + 0.4, top[1])).color(color).linewidth(2.0))
    s.text((top[0], top[1] + 0.3), name, size=7.5, color=color, ha="center")


def input_protection(s, x, y, yg, fuse=("F1", "7.5 A blade"), tvs=("D1", "SMBJ18A"),
                     q=("Q1", "P-FET −30 V, reverse polarity"), rg=("R1", "10 k"), dz=("D2", "12 V zener")):
    """fuse -> TVS to 0 V -> P-FET reverse-polarity switch. Line at y, 0 V rail at yg (<= y-4.3)."""
    s.add(elm.Fuse().at((x, y)).right().to((x + 2.0, y)).color(C_PWR))
    label2(s, (x + 1.0, y + 0.95), fuse[0], fuse[1], ha="center")
    xa = x + 3.0
    s.poly([(x + 2.0, y), (xa, y)], C_PWR)
    s.dot((xa, y), C_PWR)
    s.add(elm.Zener().at((xa, yg)).up().to((xa, y)).color(C_PWR))
    label2(s, (xa + 0.45, (y + yg) / 2 + 0.25), tvs[0], tvs[1] + " TVS")
    s.dot((xa, yg), C_GND)
    xq = xa + 3.4
    s.poly([(xa, y), (xq, y)], C_PWR)
    q1 = s.add(elm.PFet().at((xq, y)).theta(-90).anchor("drain").color("black"))
    src, g = pt(q1, "source"), pt(q1, "gate")
    label2(s, ((xq + src[0]) / 2, y + 1.55), q[0], q[1], ha="center")
    gn = (g[0], g[1] - 0.7)
    s.poly([g, gn], C_SIG, lw=1.3)
    s.dot(gn, C_SIG)
    s.add(elm.Resistor().at(gn).down().to((gn[0], yg)).color(C_SIG))
    label2(s, (gn[0] - 0.45, (gn[1] + yg) / 2 + 0.2), rg[0], rg[1], ha="right")
    s.dot((gn[0], yg), C_GND)
    zx = src[0] + 1.2
    s.poly([gn, (zx, gn[1])], C_SIG, lw=1.3)
    s.add(elm.Zener().at((zx, gn[1])).up().to((zx, y)).color(C_SIG))
    label2(s, (zx + 0.45, (gn[1] + y) / 2 + 0.2), dz[0], dz[1])
    s.poly([src, (zx, y)], C_PWR)
    s.dot((zx, y), C_PWR)
    return (zx, y)


def high_side_switch(s, x, y, q=("Q2", "P-FET −30 V 12 A"), r_gs=("R3", "100 k"), r_gc=("R4", "10 k"),
                     qn=("Q3", "MMBT3904"), r_b=("R5", "4.7 k"), r_pd=("R6", "100 k"), enable="EN"):
    """P-FET high-side switch with NPN level shifter. (x, y) is the supply node on the line.
    Returns (drain_point, lowest_y_used)."""
    s.dot((x, y), C_PWR)
    xs = x + 1.6
    s.poly([(x, y), (xs, y)], C_PWR)
    q2 = s.add(elm.PFet().at((xs, y)).theta(-90).flip().anchor("source").color("black"))
    d, g = pt(q2, "drain"), pt(q2, "gate")
    label2(s, ((xs + d[0]) / 2, y + 1.55), q[0], q[1], ha="center")
    yg = y - 3.6
    s.add(elm.Resistor().at((x, y)).down().to((x, yg)).color(C_SIG))
    label2(s, (x + 0.45, (y + yg) / 2 + 0.2), r_gs[0], r_gs[1])
    s.poly([(x, yg), (g[0], yg), g], C_SIG, lw=1.3)
    s.dot((g[0], yg), C_SIG)
    yc = yg - 2.4
    s.add(elm.Resistor().at((g[0], yg)).down().to((g[0], yc)).color(C_SIG))
    label2(s, (g[0] + 0.45, (yg + yc) / 2 + 0.2), r_gc[0], r_gc[1])
    q3 = s.add(elm.BjtNpn().at((g[0], yc)).theta(0).anchor("collector").color("black"))
    b, e = pt(q3, "base"), pt(q3, "emitter")
    label2(s, (g[0] + 0.55, yc - 0.5), qn[0], qn[1])
    gnd(s, e, 0.4)
    xb = b[0] - 2.6
    s.add(elm.Resistor().at(b).left().to((xb, b[1])).color(C_SIG))
    label2(s, ((b[0] + xb) / 2, b[1] + 0.95), r_b[0], r_b[1], ha="center")
    xpd = b[0] - 0.4
    s.dot((xpd, b[1]), C_SIG)
    s.add(elm.Resistor().at((xpd, b[1])).down().to((xpd, b[1] - 2.0)).color(C_SIG))
    label2(s, (xpd - 0.45, b[1] - 0.9), r_pd[0], r_pd[1], ha="right")
    gnd(s, (xpd, b[1] - 2.0), 0.3)
    netlabel(s, (xb, b[1]), enable, C_SIG, ha="right", stub=(-0.4, 0.0))
    return d, min(e[1] - 1.2, b[1] - 3.0)


def leak_input(s, x, y, ref_r=("R8", "10 k"), ref_c=("C1", "100 nF"), ref_pu=("R9", "100 k"), adc="LEAK1", probe="LK1"):
    """net label ADC -> node: C to 0 V, pull-up to 3V3_SUP, series R to probe A (probe B to 0 V)."""
    netlabel(s, (x, y), adc, C_SIG, ha="right", stub=(-0.3, 0.0))
    n = (x + 0.8, y)
    s.poly([(x, y), n], C_SIG, lw=1.3)
    s.dot(n, C_SIG)
    s.add(elm.Capacitor().at(n).down().to((n[0], y - 1.8)).color(C_SIG))
    label2(s, (n[0] - 0.4, y - 0.7), ref_c[0], ref_c[1], ha="right")
    gnd(s, (n[0], y - 1.8), 0.3)
    s.add(elm.Resistor().at(n).up().to((n[0], y + 2.0)).color(C_SIG))
    label2(s, (n[0] - 0.4, y + 1.2), ref_pu[0], ref_pu[1], ha="right")
    rail(s, (n[0], y + 2.0), "3V3_SUP", stub=0.3)
    s.add(elm.Resistor().at(n).right().to((n[0] + 2.4, y)).color(C_SIG))
    label2(s, (n[0] + 1.2, y + 0.95), ref_r[0], ref_r[1], ha="center")
    pa = (n[0] + 3.2, y)
    s.poly([(n[0] + 2.4, y), pa], C_SIG, lw=1.3)
    s.add(elm.Dot(open=True, radius=0.14).at(pa).color(C_SIG))
    pb = (pa[0], y - 1.1)
    s.add(elm.Dot(open=True, radius=0.14).at(pb).color(C_GND))
    gnd(s, (pb[0], pb[1] - 0.14), 0.4)
    s.text((pa[0] + 0.35, y), f"{probe}-A", size=8.5)
    s.text((pa[0] + 0.35, pb[1]), f"{probe}-B", size=8.5)
    s.text((pa[0] + 0.35, y - 0.55), "gold pads, pod low point", size=7, color=C_NOTE)
    return pa


def i2c_bus(s, x, y_sda, y_scl, length, pullups=(("R6", "4.7 k"), ("R7", "4.7 k")), rail_name="3V3_SUP"):
    """two horizontal bus lines with pull-ups at the left end to one shared rail"""
    s.poly([(x, y_sda), (x + length, y_sda)], C_SIG, lw=1.5)
    s.poly([(x, y_scl), (x + length, y_scl)], C_SIG, lw=1.5)
    s.text((x - 0.15, y_sda), "I2C_SDA", size=8, color=C_SIG, ha="right")
    s.text((x - 0.15, y_scl), "I2C_SCL", size=8, color=C_SIG, ha="right")
    top = max(y_sda, y_scl) + 2.6
    xs = []
    for k, (yy, (ref, val)) in enumerate(((y_sda, pullups[0]), (y_scl, pullups[1]))):
        xx = x + 0.8 + 1.8 * k
        xs.append(xx)
        s.dot((xx, yy), C_SIG)
        s.add(elm.Resistor().at((xx, yy)).up().to((xx, top)).color(C_SIG))
        label2(s, (xx + 0.5, top - 0.7), ref, val)
    s.add(elm.Line().at((xs[0] - 0.4, top)).to((xs[-1] + 0.4, top)).color(C_RAIL).linewidth(2.0))
    s.text(((xs[0] + xs[-1]) / 2, top + 0.32), rail_name, size=7.5, color=C_RAIL, ha="center")


def drop(s, x, y_sda, y_scl, ybox, dx=1.2):
    """vertical taps from the bus down to a device's SDA (x) and SCL (x+dx) pins"""
    s.dot((x, y_sda), C_SIG)
    s.dot((x + dx, y_scl), C_SIG)
    s.poly([(x, y_sda), (x, ybox)], C_SIG, lw=1.2)
    s.poly([(x + dx, y_scl), (x + dx, ybox)], C_SIG, lw=1.2)


def led_indicator(s, x, y, ref_r=("R12", "1 k"), ref_d=("D3", "green LED"), net="STATUS_LED"):
    netlabel(s, (x, y), net, C_SIG, ha="right", stub=(-0.3, 0.0))
    s.add(elm.Resistor().at((x, y)).right().to((x + 2.2, y)).color(C_SIG))
    label2(s, (x + 1.1, y + 0.95), ref_r[0], ref_r[1], ha="center")
    s.add(elm.LED().at((x + 2.2, y)).down().to((x + 2.2, y - 2.0)).color(C_SIG))
    label2(s, (x + 3.25, y - 0.8), ref_d[0], ref_d[1])
    gnd(s, (x + 2.2, y - 2.0), 0.3)
