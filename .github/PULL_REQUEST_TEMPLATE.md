## What this changes

## Why

## Checklist

- [ ] `python -m pytest -q software/tests` passes
- [ ] Drawings rebuilt with `python hardware/src/build_all.py` (if `hardware/src` changed)
- [ ] `python tools/check_hardware.py` passes
- [ ] Revision letter raised on any released sheet that changed
- [ ] BOM and wiring tables updated for new parts or wires
- [ ] CHANGELOG.md updated under *Unreleased*
- [ ] Commits signed off (`git commit -s`)
