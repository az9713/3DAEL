# 3DAEL v0.4 results: 1,200 blind trials on the fixed corpus

Run date: 2026-12-05. Judge: Claude Sonnet through Claude Code (`claude -p --model sonnet`), 2 screenshots per trial, same prompt as v0.3.
Raw data: `trials_key.json` (hidden labels), `judgments.jsonl` (1,200 verdict sets), `summary.md` / `summary.json` (tables).
Trial design and the reasons for 1,200 calls: [docs/trial-design.md](../../docs/trial-design.md).


[Scene-aware psychometric analysis — live report](https://az9713.github.io/3DAEL/results/v0.4/psychometrics/report.html) · [Python implementation, tests and numerical results](psychometrics/README.md).

The offline reanalysis compares pooled and scene-aware curves with scene-cluster bootstrap intervals and leave-one-scene-out validation, using the existing 1,200 judgments only.

## What changed from v0.3

1. **Shadow fix in all 10 scenes.** v0.3 used `shadow.bias = -0.0005` with the default shadow camera (far = 500). The bias was too large for that depth range, so every shadow started about 0.25 units away from its object ("peter-panning"). v0.4 sets `sun.shadow.camera.near = 1` and `far = 25`. Shadows now touch their objects. The v0.3 `floating` and `shadow` numbers came from scenes with detached shadows.
2. **4 shadow scenes re-lit.** `gears`, `lamp`, `tank` and `turbine` failed LGT-01 when clean in v0.3. They now have a side light at `(-6, 6, -1)`, a lighter floor (`0x6f7f92`) and a shadow camera of ±7. Check: `harness/baseline.py` judged the clean screenshots 50 times and all 50 passed LGT-01 (`results/baseline_check.jsonl`, tag `iter2`).
3. **3 repeats per trial.** 10 scenes × 4 operators × 5 magnitudes × 3 repeats = 600 mutated trials, plus 600 paired clean trials. That is n = 30 per (operator, magnitude) cell and n = 150 clean trials per operator.

## Results

| Operator | Hit rate m = 0.2, 0.4, 0.6, 0.8, 1.0 | False alarm (all 10 scenes) | m50 (valid baselines) | v0.3 m50 |
| --- | --- | --- | --- | --- |
| floating | 0.17, 0.43, 0.50, 0.57, 0.60 | 0.00 | 0.60 (10 scenes) | 0.44 |
| shadow | 0.00, 0.00, 0.00, 0.17, 1.00 | 0.00 | 0.88 (10 scenes) | 0.88 (6 scenes) |
| roughness | 0.27, 0.50, 0.50, 0.50, 0.50 | 0.02 | not reached | 0.64 |
| fov | 0.00, 0.00, 0.43, 0.80, 1.00 | 0.01 | 0.638 (10 scenes) | 0.615 |

Findings:

1. **The shadow fix worked.** The shadow false-alarm rate fell from 0.42 (v0.3, all 10 scenes) to 0.00 (0 of 150 clean trials). All 10 scenes are now valid shadow baselines.
2. **The judge notices a shadow only when it is gone.** Hit rate is 0 of 30 at m = 0.2, 0.4 and 0.6, 5 of 30 at m = 0.8 and 30 of 30 at m = 1.0. A shadow at 20% of its normal intensity passes 83% of the time. In v0.3 the lower-magnitude hits (0.4 to 0.5) came from the 4 invalid scenes, which failed whether or not they were mutated.
3. **Roughness splits the corpus in two.** 5 curved subjects (`character`, `chess`, `headphones`, `pendulum`, `vase`) gave 68 of 75 hits. 5 flat-faced subjects (`chair`, `gears`, `lamp`, `tank`, `turbine`) gave 0 of 75. So the hit rate stops at 0.50 and m50 is never reached. The v0.3 value of 0.64 was one cell at 0.60 out of n = 10, which is within noise of 0.50.
4. **Floating detection still depends on absolute gap size.** `chess` and `gears` gave 0 of 15 hits each, as in v0.3. The top hit rate is 0.60 at m = 1.0, against 0.8 in v0.3. Cause not tested: the attached shadows, n = 10 against n = 30, or both.
5. **2 scenes needed a wider camera, and now pass.** In the first v0.4 pass, the clean `turbine` failed CAM-01 in 15 of 15 trials (a rotor blade tip crossed the top edge of the frame), and the clean `chess` failed in 11 of 15 (the board's near corner crossed the bottom edge). That was a fixture framing problem, not a judge error. Fix: `turbine` camera moved from `(3.2, 2.2, 4.4)` to `(4.2, 2.6, 5.8)`, looking at `(0, 1.5, 0)`; `chess` camera moved from `(0, 2.4, 2.6)` to `(0, 2.9, 3.3)`. Gate: the clean screenshots passed CAM-01 in 10 of 10 judgements (`baseline_check.jsonl`, tag `cam-iter1`). The 60 `fov` trials of these 2 scenes were then captured and judged again. Now every clean scene fails each criterion in at most 2 of 15 trials, so all 10 scenes are valid baselines for all 4 operators. The first-pass judgements are kept in `harness/.cache/v0.4_old_frame/` (not committed).
6. **Off-target FAILs fell for floating** from 0.29 in v0.3 to 0.22.

## Limits

- The 3 repeats re-judge the same screenshots. They measure the judge's run-to-run variation, not variation between scenes. For between-scene variation the sample size per cell is closer to 10 (see `docs/trial-design.md`).
- m50 uses linear interpolation between grid points. A fitted curve with bootstrap intervals over scenes is the next step.
- The `floating`, `shadow` and `roughness` trials of `turbine` and `chess` (180 trials) were judged with the earlier camera. Their clean versions passed those criteria in 0 to 1 of 15 trials, so they are valid baselines, but the framing differs from the `fov` trials of the same scenes. A full re-run of these 2 scenes costs 180 more judge calls.
- One judge, one prompt, 2 static screenshots.
