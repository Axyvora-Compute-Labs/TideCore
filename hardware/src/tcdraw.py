"""tcdraw: drawing helpers for TideCore schematics.

Every sheet gets the same formal frame: a border, a notes panel, a net-colour key
and a title block (drawing number, revision, sheet, date, licence, sign-off).
Diagrams are generated from code so they can be reviewed and diffed like software.

SPDX-License-Identifier: CERN-OHL-P-2.0
"""
from __future__ import annotations

import os
from dataclasses import dataclass, field

import matplotlib as mpl
import schemdraw
import schemdraw.elements as elm

schemdraw.use("matplotlib")
mpl.rcParams["font.family"] = ["Inter", "DejaVu Sans"]
mpl.rcParams["pdf.fonttype"] = 42
mpl.rcParams["svg.fonttype"] = "path"
mpl.rcParams["svg.hashsalt"] = "tidecore"  # deterministic SVG ids
# Reproducible SVG/PDF output: matplotlib stamps files with SOURCE_DATE_EPOCH when it is set.
# Pinned to the drawing date so a rebuild of unchanged sources gives identical files.
os.environ.setdefault("SOURCE_DATE_EPOCH", "1797120000")  # 2026-12-13T00:00:00Z
mpl.rcParams["path.simplify"] = False

# ---- net colours (kept consistent across every sheet) ----
C_PWR = "#c62828"    # battery-side positive DC
C_PV = "#ef6c00"     # photovoltaic
C_GND = "#37474f"    # 0 V / negative return
C_RAIL = "#ad1457"   # regulated rails (5 V, 12 V aux, 19 V)
C_SIG = "#1565c0"    # I2C / UART / GPIO / analog sense
C_ETH = "#00897b"    # Ethernet / fibre / data
C_NOTE = "#455a64"
C_FRAME = "#263238"
C_PROP = "#9e9e9e"   # proprietary (not in this repository)

NET_KEY = [(C_PV, "PV"), (C_PWR, "+DC battery / bus"), (C_RAIL, "Regulated rail"), (C_GND, "0 V return"),
           (C_SIG, "Signal / control"), (C_ETH, "Ethernet / data")]

OUT_DIR = os.path.join(os.path.dirname(__file__), "..", "schematics")
DATE = "2026-12-13"


def P(lab, anchor, num=None):
    """pin descriptor"""
    return (lab, anchor, num)


@dataclass
class Sheet:
    number: str
    title: str
    subtitle: str
    sheet: int = 1
    of: int = 1
    rev: str = "A"
    status: str = "Released for prototype"
    notes: list = field(default_factory=list)
    d: schemdraw.Drawing = None

    def __post_init__(self):
        self.d = schemdraw.Drawing(show=False)
        self.d.config(fontsize=10, unit=2.0, lw=1.6, font="Inter", inches_per_unit=0.30)

    # ------------------------------------------------------------ primitives
    def add(self, e):
        self.d.add(e)
        return e

    def block(self, ref, name, xy, size, left=(), right=(), top=(), bottom=(), spec=None,
              fill="#f5f7fa", edge="black", ls="-", pin_size=8.5, label_color="black", inner=None):
        """Module block. Pins are listed top-to-bottom (left/right sides) or left-to-right (top/bottom).
        Title and spec lines sit above the block so they never collide with pin labels."""
        # Pins sit at exact fractions (i+1)/(n+1) of each side. Schemdraw counts left/right pins
        # from the bottom, so those lists are reversed to keep the top-to-bottom convention.
        pins = []
        for side, plist in (("left", left), ("right", right), ("top", top), ("bottom", bottom)):
            seq = list(reversed(plist)) if side in ("left", "right") else list(plist)
            for lab, an, num in seq:
                pins.append(elm.IcPin(name=lab, pin=num, side=side, anchorname=an))
        ic = elm.Ic(size=size, pins=pins, leadlen=0.55, lsize=pin_size, plblsize=7.5)
        w_, h_ = size
        for code, plist, length in (("L", left, h_), ("R", right, h_), ("T", top, w_), ("B", bottom, w_)):
            n = len(plist)
            if n:
                ic.side(code, spacing=(length / (n + 1)) if n > 1 else 0, pad=length / (n + 1),
                        leadlen=0.55, label_size=pin_size, pinlabel_size=7.5)
        ic = ic.at(xy).theta(0).anchor("center").fill(fill).color(edge)
        if ls != "-":
            ic = ic.linestyle(ls)
        self.add(ic)
        x, y = xy
        w, h = size
        spec = list(spec or [])
        below = bool(top) and not bottom
        if below:
            ybase = y - h / 2 - 0.45
            self.text((x - w / 2, ybase), f"{ref}   {name}", size=10, color=label_color, ha="left")
            for k, line in enumerate(spec):
                self.text((x - w / 2, ybase - 0.42 - 0.40 * k), line, size=8, color=C_NOTE, ha="left")
        else:
            ytop = y + h / 2 + (0.75 if top else 0.0)
            for k, line in enumerate(reversed(spec)):
                self.text((x - w / 2, ytop + 0.34 + 0.40 * k), line, size=8, color=C_NOTE, ha="left")
            self.text((x - w / 2, ytop + 0.40 + 0.40 * len(spec) + 0.06), f"{ref}   {name}", size=10, color=label_color, ha="left")
        if inner:
            for k, line in enumerate(inner):
                self.text((x, y + 0.2 * (len(inner) - 1) - 0.4 * k), line, size=8, color=C_NOTE, ha="center")
        return ic

    def text(self, xy, s, size=9, color="black", ha="left", va="center", rot=0):
        lab = elm.Label().at(xy)
        self.add(lab.label(s, fontsize=size, color=color, halign=ha, valign=va, rotate=rot, font="Inter"))
        return lab

    def wire(self, a, b, color=C_PWR, shape="-", k=None, lw=1.8):
        w = elm.Wire(shape, k=k) if k is not None else elm.Wire(shape)
        self.add(w.at(a).to(b).color(color).linewidth(lw))
        return w

    def poly(self, pts, color=C_PWR, lw=1.8):
        for a, b in zip(pts[:-1], pts[1:]):
            self.add(elm.Line().at(a).to(b).color(color).linewidth(lw))

    def dot(self, xy, color="black"):
        self.add(elm.Dot(radius=0.09).at(xy).color(color))

    def tp(self, xy, name, color=C_PWR, side="up", txt=None):
        """test point: short stub to an open circle"""
        dx, dy = {"up": (0, 0.7), "down": (0, -0.7), "left": (-0.7, 0), "right": (0.7, 0)}[side]
        end = (xy[0] + dx, xy[1] + dy)
        self.add(elm.Line().at(xy).to(end).color(color).linewidth(1.2))
        self.add(elm.Dot(open=True, radius=0.13).at(end).color(color))
        off = {"up": (0, 0.42), "down": (0, -0.42), "left": (-0.3, 0), "right": (0.3, 0)}[side]
        ha = {"up": "center", "down": "center", "left": "right", "right": "left"}[side]
        self.text((end[0] + off[0], end[1] + off[1]), name + (f"  {txt}" if txt else ""), size=8, color=color, ha=ha)
        self.dot(xy, color)

    def offsheet(self, xy, name, direction="right", color=C_SIG, ref=None):
        """off-sheet connector: flag shape with net name and target drawing"""
        self.add(elm.Tag(width=0.24 * len(name) + 0.9, height=0.55).at(xy)
                 .theta({"right": 0, "left": 180, "up": 90, "down": -90}[direction])
                 .label(name, fontsize=8).color(color).fill("#ffffff"))
        if ref:
            off = {"right": (1.5, -0.55), "left": (-1.5, -0.55), "up": (0.3, 1.6), "down": (0.3, -1.6)}[direction]
            self.text((xy[0] + off[0], xy[1] + off[1]), ref, size=7, color=C_NOTE, ha="center")

    def ground(self, xy, color=C_GND, label="0V"):
        self.add(elm.Ground().at(xy).theta(0).color(color))
        if label:
            self.text((xy[0] + 0.35, xy[1] - 0.15), label, size=7.5, color=color)

    def net(self, xy, name, color=C_PWR, ha="left", dy=0.25):
        self.text((xy[0], xy[1] + dy), name, size=8, color=color, ha=ha, va="bottom")

    def box(self, x0, y0, x1, y1, color=C_PROP, ls="--", fill=None, lw=1.2):
        r = elm.Rect(corner1=(x0, y0), corner2=(x1, y1), lw=lw, ls=ls, fill=fill).at((0, 0)).theta(0).color(color)
        self.add(r)

    # ------------------------------------------------------------ frame + title block
    def finish(self, basename):
        d = self.d
        bb = d.get_bbox()
        m = 2.2
        x0, x1 = bb.xmin - m, bb.xmax + m
        ytop = bb.ymax + m
        tb_w, tb_h = 17.0, 5.4
        notes_lines = sum(1 + len(n) // 120 for n in self.notes)
        notes_h = max(tb_h, 0.95 + 0.42 * notes_lines + 1.2)
        ybot_content = bb.ymin - 0.8
        yb = ybot_content - notes_h - 0.6
        x1 = max(x1, x0 + tb_w + 24)
        fr = C_FRAME
        # outer + inner border
        self.box(x0 - 0.5, yb - 0.5, x1 + 0.5, ytop + 0.5, color=fr, ls="-", lw=2.2)
        self.box(x0, yb, x1, ytop, color=fr, ls="-", lw=0.9)
        # zone ticks along the top edge
        nz = 8
        for i in range(1, nz):
            xx = x0 + (x1 - x0) * i / nz
            self.add(elm.Line().at((xx, ytop)).to((xx, ytop + 0.5)).color(fr).linewidth(0.8))
        for i in range(nz):
            xx = x0 + (x1 - x0) * (i + 0.5) / nz
            self.text((xx, ytop + 0.25), str(i + 1), size=7, color=fr, ha="center")
        # separator above notes / title row
        ysep = yb + notes_h + 0.3
        self.add(elm.Line().at((x0, ysep)).to((x1, ysep)).color(fr).linewidth(0.8))
        # notes panel
        tx = x1 - tb_w
        self.add(elm.Line().at((tx, yb)).to((tx, ysep)).color(fr).linewidth(0.8))
        self.text((x0 + 0.4, ysep - 0.45), "NOTES", size=8.5, color=fr, ha="left")
        y = ysep - 1.0
        for i, n in enumerate(self.notes, 1):
            words, lines, cur = n.split(), [], ""
            for w_ in words:
                if len(cur) + len(w_) + 1 > 118:
                    lines.append(cur); cur = w_
                else:
                    cur = (cur + " " + w_).strip()
            lines.append(cur)
            for j, ln in enumerate(lines):
                self.text((x0 + 0.4, y), (f"{i}.  " if j == 0 else "     ") + ln, size=8, color=C_NOTE, ha="left")
                y -= 0.42
        # net colour key (bottom of notes panel)
        kx = x0 + 0.4
        ky = yb + 0.45
        for c, nm in NET_KEY:
            self.add(elm.Line().at((kx, ky)).to((kx + 0.8, ky)).color(c).linewidth(2.4))
            self.text((kx + 1.0, ky), nm, size=7.5, color=C_NOTE)
            kx += 1.25 + 0.135 * len(nm) + 0.6
        # title block
        rows = [ysep, ysep - 1.25, ysep - 2.45, ysep - 3.45, ysep - 4.45, yb]
        rows = [r for r in rows if r >= yb]
        for r in rows[1:-1]:
            self.add(elm.Line().at((tx, r)).to((x1, r)).color(fr).linewidth(0.8))
        self.text((tx + 0.35, ysep - 0.42), "AXYVORA COMPUTE LABS  ·  TideCore open hardware", size=8, color=C_NOTE)
        self.text((tx + 0.35, ysep - 0.92), self.title, size=11.5, color="black")
        self.text((tx + 0.35, ysep - 1.85), self.subtitle, size=8.5, color=C_NOTE)
        cells = [("Drawing no.", self.number), ("Rev", self.rev), ("Sheet", f"{self.sheet} of {self.of}"), ("Date", DATE)]
        cw = [5.2, 2.6, 3.4, 5.8]
        cx = tx
        for (k, v), w_ in zip(cells, cw):
            self.text((cx + 0.3, ysep - 2.75), k, size=7, color=C_NOTE)
            self.text((cx + 0.3, ysep - 3.15), v, size=9.5, color="black")
            cx += w_
            if cx < x1 - 0.1:
                self.add(elm.Line().at((cx, ysep - 2.45)).to((cx, ysep - 3.45)).color(fr).linewidth(0.6))
        cells2 = [("Licence", "CERN-OHL-P-2.0"), ("Status", self.status)]
        cx = tx
        for (k, v), w_ in zip(cells2, [5.2, 11.8]):
            self.text((cx + 0.3, ysep - 3.75), k, size=7, color=C_NOTE)
            self.text((cx + 0.3, ysep - 4.15), v, size=9, color="black")
            cx += w_
            if cx < x1 - 0.1:
                self.add(elm.Line().at((cx, ysep - 3.45)).to((cx, ysep - 4.45)).color(fr).linewidth(0.6))
        cells3 = [("Drawn", "TideCore team"), ("Checked", ""), ("Approved", "")]
        cx = tx
        for (k, v), w_ in zip(cells3, [5.2, 5.9, 5.9]):
            self.text((cx + 0.3, ysep - 4.75), k, size=7, color=C_NOTE)
            self.text((cx + 0.3, ysep - 5.12), v, size=8.5, color="black")
            cx += w_
            if cx < x1 - 0.1:
                self.add(elm.Line().at((cx, ysep - 4.45)).to((cx, yb)).color(fr).linewidth(0.6))
        os.makedirs(OUT_DIR, exist_ok=True)
        for ext, kw in (("svg", {}), ("pdf", {}), ("png", {"dpi": 150})):
            d.save(os.path.join(OUT_DIR, f"{basename}.{ext}"), transparent=False, **kw)
        return os.path.join(OUT_DIR, basename)
