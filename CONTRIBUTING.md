# Contributing to TideCore

Thank you for helping. Contributions of every size are welcome: a typo, a test result from your
own bench kit, a better part choice, a new driver, or a whole drawing.

## Before you start

- For anything larger than a small fix, open an issue first so we can agree on the approach.
- Use the issue templates: **Bug**, **Hardware or drawing issue**, or **Test report**.
- Safety problems in a design go through [SECURITY.md](SECURITY.md), not public issues.

## Making a change

1. Fork the repository and create a branch from `main`.
2. Make the change, with tests or a rebuilt drawing as described below.
3. Run the checks:

   ```bash
   pip install "./software[dev]" -r hardware/requirements.txt
   python -m pytest -q software/tests
   python hardware/src/build_all.py
   python tools/check_hardware.py
   ```

4. Update [CHANGELOG.md](CHANGELOG.md) under *Unreleased*.
5. Open a pull request using the template.

### Software

- Python 3.10 or later, standard library only in `tidecore/` (optional extras go in
  `pyproject.toml`).
- Add or update tests in `software/tests/` for any behaviour change.
- Changes to the telemetry JSON must keep [`schemas/telemetry.schema.json`](schemas/telemetry.schema.json)
  in step. Adding a field is fine; removing or renaming one needs a new schema version.

### Hardware and drawings

- Drawings are generated: edit `hardware/src/sch_*.py`, never the PDF, SVG or PNG files.
- Rebuild with `python hardware/src/build_all.py` and commit the regenerated files with the source.
- A change to a released sheet raises its revision letter (`rev=` in the `Sheet(...)` call).
- Every reference designator on a drawing must be in the phase BOM, and every W-number in the
  phase wiring table. `tools/check_hardware.py` enforces this.
- Give a part a specification that any supplier can meet. Name an `example_part` only if you
  have checked that it meets the specification. Leave `unit_cost_inr` empty.

### Documentation

Plain, direct English. Test procedures state the pass criterion before the method. Put numbers
from the energy model in the docs only after rerunning `software/tools/resource_model.py`.

## Licensing of contributions

By contributing you agree that your contribution is licensed under the licence of the folder it
goes into: Apache-2.0 for software, CERN-OHL-P-2.0 for hardware, CC BY 4.0 for documentation.

Sign off each commit to certify the [Developer Certificate of Origin](https://developercertificate.org/):

```bash
git commit -s -m "Describe the change"
```

## Conduct

Everyone taking part follows the [Code of Conduct](CODE_OF_CONDUCT.md).
