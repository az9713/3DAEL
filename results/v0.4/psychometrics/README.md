# 3DAEL v0.4 — scene-aware psychometrics

Offline analysis of 1,200 existing judgments. No paid judge calls or repository changes. `data/cells.json` contains actual scene-level sufficient statistics extracted from the original GitHub files, with their blob SHAs. It is not synthetic trial data. Raw records are not redistributed; use the optional raw loader to rebuild counts. The 10 tests use real counts plus synthetic loader fixtures.

## Run

```sh
python -m pip install -r requirements.txt
python -m unittest -v
python psychometrics.py --bootstrap 1000 --seed 3404
python report.py
```

For original raw archive input:

```sh
python psychometrics.py --key path/to/trials_key.json --judgments path/to/judgments.jsonl --bootstrap 1000 --seed 3404
```

`report.py` uses bundled archived cells for reporting and sensitivity; use the matching v0.4 archive only. Outputs `results.json` (all parameters, NLL, pointwise bands, bootstrap thresholds, reach fractions, conditional intervals, LOSO per-scene losses), `sensitivity.json`, `report.html`. `NR` in report / `>1` in JSON means no crossing in domain, including thresholds that may never exist. Bootstrap is stratified by geometry, not trial-level. See report for assumptions, limits and verification proposals.

Executed using Python 3.13.5, NumPy 2.3.5, SciPy 1.17.0. All 10 tests passed. Raw-file integration was executed in the read-only GitHub extraction step, while local raw loader was exercised on a synthetic fixture.
