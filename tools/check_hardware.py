#!/usr/bin/env python3
"""Consistency checks for the TideCore hardware package.

    python tools/check_hardware.py

Checks
  1. Every file linked from the drawing register (hardware/README.md) exists, and every
     schematic, BOM and wiring table in the repository is listed there.
  2. BOM tables: header, quantities, unique reference designators per assembly, cost column.
  3. Wiring tables: header and unique wire IDs.
  4. Every wire ID printed on a drawing (W-number in the sheet source) is in that phase's
     wiring table.
  5. Every reference designator placed on a drawing is in that phase's BOM.

Exit status is 0 when all checks pass, 1 otherwise.

SPDX-License-Identifier: Apache-2.0
"""
from __future__ import annotations

import csv
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HW = ROOT / "hardware"

BOM_HEADER = ["assembly", "refdes", "qty", "unit", "description", "spec", "example_part", "notes", "unit_cost_inr"]
WIR_HEADER = ["wire_id", "from_ref", "from_pin", "to_ref", "to_pin", "net", "conductor_mm2", "colour",
              "max_current_A", "protection", "length_m", "notes"]

# sheet source -> (BOM files, wiring file or None)
SHEETS = {
    "sch_shoreline.py": (["TC-BOM-000_shoreline.csv"], "TC-WIR-000_shoreline.csv"),
    "sch_harbor.py": (["TC-BOM-100_harbor.csv"], "TC-WIR-100_harbor.csv"),
    "sch_coastal.py": (["TC-BOM-200_coastal.csv", "TC-BOM-100_harbor.csv"], "TC-WIR-200_coastal.csv"),
    "sch_bluewater.py": (["TC-BOM-300_bluewater_reference.csv"], None),
    "sch_pwr01.py": (["TC-BOM-901_tc-pwr-01.csv"], None),
}
# drawn on a sheet but not purchased as a separate item
NOT_IN_BOM = {"PC1", "J8", "J12", "POD"}

REF = r"[A-Z]{1,4}\d{1,3}"
RANGE = re.compile(rf"^({REF})\s*[–-]\s*({REF})$")

errors: list[str] = []


def err(msg: str) -> None:
    errors.append(msg)


def expand(refdes: str) -> list[str]:
    """'R3' -> ['R3'];  'F6–F9' -> ['F6', 'F7', 'F8', 'F9'];  'W5, W6' -> ['W5', 'W6']"""
    out = []
    for part in [p.strip() for p in refdes.split(",") if p.strip()]:
        m = RANGE.match(part)
        if m:
            a, b = m.groups()
            pa, na = re.match(r"([A-Z]+)(\d+)", a).groups()
            pb, nb = re.match(r"([A-Z]+)(\d+)", b).groups()
            if pa != pb or int(nb) < int(na):
                err(f"bad range {refdes!r}")
                continue
            out += [f"{pa}{n}" for n in range(int(na), int(nb) + 1)]
        else:
            out.append(part)
    return out


def read_csv(path: Path, header: list[str]) -> list[dict]:
    with path.open(newline="", encoding="utf-8") as f:
        rows = list(csv.reader(f))
    if not rows or rows[0] != header:
        err(f"{path.relative_to(ROOT)}: header must be {','.join(header)}")
        return []
    out = []
    for i, r in enumerate(rows[1:], start=2):
        if len(r) != len(header):
            err(f"{path.relative_to(ROOT)}:{i}: expected {len(header)} columns, found {len(r)}")
            continue
        out.append(dict(zip(header, r)))
    return out


def check_register() -> None:
    readme = HW / "README.md"
    if not readme.exists():
        err("hardware/README.md (drawing register) is missing")
        return
    text = readme.read_text(encoding="utf-8")
    links = set(re.findall(r"\]\(([^)]+)\)", text))
    for link in links:
        if link.startswith(("http://", "https://", "#")):
            continue
        if not (HW / link).exists():
            err(f"hardware/README.md links to a missing file: {link}")
    linked_stems = {Path(l).stem for l in links}
    for f in sorted((HW / "schematics").glob("*")):
        if f.suffix in (".svg", ".pdf", ".png") and f.stem not in linked_stems:
            err(f"schematic {f.name} is not in the drawing register")
    for sub in ("bom", "wiring"):
        for f in sorted((HW / sub).glob("*.csv")):
            if f"{sub}/{f.name}" not in links:
                err(f"{sub}/{f.name} is not in the drawing register")
    for stem in {Path(l).stem for l in links if l.startswith("schematics/")}:
        for ext in (".svg", ".pdf", ".png"):
            if not (HW / "schematics" / f"{stem}{ext}").exists():
                err(f"schematic {stem}{ext} has not been built (run hardware/src/build_all.py)")


def check_boms() -> dict[str, set[str]]:
    refs_by_file: dict[str, set[str]] = {}
    for f in sorted((HW / "bom").glob("*.csv")):
        rows = read_csv(f, BOM_HEADER)
        seen: dict[tuple[str, str], int] = {}
        refs = set()
        for i, r in enumerate(rows, start=2):
            where = f"bom/{f.name}:{i}"
            if not r["refdes"] or not r["description"] or not r["assembly"]:
                err(f"{where}: assembly, refdes and description are required")
            try:
                if float(r["qty"]) <= 0:
                    raise ValueError
            except ValueError:
                err(f"{where}: qty must be a positive number, got {r['qty']!r}")
            if r["unit_cost_inr"].strip():
                try:
                    float(r["unit_cost_inr"])
                except ValueError:
                    err(f"{where}: unit_cost_inr must be empty or a number")
            for ref in expand(r["refdes"]):
                key = (r["assembly"], ref)
                if key in seen:
                    err(f"{where}: {ref} already used in assembly {r['assembly']!r} (line {seen[key]})")
                seen[key] = i
                refs.add(ref)
        refs_by_file[f.name] = refs
    return refs_by_file


def check_wiring() -> dict[str, set[str]]:
    ids_by_file: dict[str, set[str]] = {}
    for f in sorted((HW / "wiring").glob("*.csv")):
        rows = read_csv(f, WIR_HEADER)
        ids = set()
        for i, r in enumerate(rows, start=2):
            wid = r["wire_id"]
            if not re.fullmatch(r"W\d+", wid):
                err(f"wiring/{f.name}:{i}: wire_id {wid!r} must look like W12")
            if wid in ids:
                err(f"wiring/{f.name}:{i}: duplicate wire_id {wid}")
            ids.add(wid)
        ids_by_file[f.name] = ids
    return ids_by_file


def drawing_refs(src: str) -> set[str]:
    refs = set()
    for m in re.finditer(r"\.block\(\s*\"([^\"]+)\"", src):          # s.block("U1", ...)
        refs.update(expand(m.group(1)))
    for m in re.finditer(r"\bblk\(s,[^\"]*\"([^\"]+)\"", src):       # blk(s, x0, y0, x1, y1, "U3  title")
        head = m.group(1).split("  ")[0]
        for part in head.split("+"):
            refs.update(expand(part.strip()))
    for m in re.finditer(rf"(?<![A-Za-z])\(\"({REF}(?:[–-]{REF})?)\", \"", src):   # ("R5", "4.7 k"), not P("A0", ..)
        refs.update(expand(m.group(1)))
    for m in re.finditer(rf"label2\(s, \([^)]*\), \"({REF}(?:[–-]{REF})?)\"", src):
        refs.update(expand(m.group(1)))
    return {r for r in refs if re.fullmatch(REF, r)}


def check_drawings(refs_by_file: dict[str, set[str]], ids_by_file: dict[str, set[str]]) -> None:
    for name, (boms, wiring) in SHEETS.items():
        path = HW / "src" / name
        if not path.exists():
            err(f"hardware/src/{name} is missing")
            continue
        src = path.read_text(encoding="utf-8")
        bom_refs = set().union(*(refs_by_file.get(b, set()) for b in boms))
        for ref in sorted(drawing_refs(src) - NOT_IN_BOM):
            if ref not in bom_refs:
                err(f"{name}: {ref} is on the drawing but not in {', '.join(boms)}")
        if wiring:
            wire_ids = {f"W{n}" for n in re.findall(r"\"[^\"\n]*?\bW(\d+)\b", src)}
            wire_ids |= {f"W{n}" for n in re.findall(r"W\d+/W(\d+)", src)}
            for wid in sorted(wire_ids - ids_by_file.get(wiring, set()), key=lambda w: int(w[1:])):
                err(f"{name}: wire {wid} is on the drawing but not in wiring/{wiring}")


def main() -> int:
    check_register()
    refs = check_boms()
    ids = check_wiring()
    check_drawings(refs, ids)
    if errors:
        print(f"check_hardware: {len(errors)} problem(s)")
        for e in errors:
            print("  -", e)
        return 1
    n_bom = sum(len(v) for v in refs.values())
    n_wir = sum(len(v) for v in ids.values())
    print(f"check_hardware: OK ({len(refs)} BOMs, {n_bom} references, {len(ids)} wiring tables, {n_wir} wires)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
