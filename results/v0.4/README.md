# 3DAEL v0.4 results: 1,200 blind trials on the fixed corpus

Run date: 2026-12-05. Judge: Claude Sonnet through Claude Code (`claude -p --model sonnet`), 2 screenshots per trial, same prompt as v0.3.
Raw data: `trials_key.json` (hidden labels), `judgments.jsonl` (1,200 verdict sets), `summary.md` / `summary.json` (tables).
Trial design and the reasons for 1,200 calls: [docs/trial-design.md](../../docs/trial-design.md).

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
| fov | 0.13, 0.13, 0.37, 0.90, 1.00 | 0.18 | 0.663 (8 scenes) | 0.615 |

Findings:

1. **The shadow fix worked.** The shadow false-alarm rate fell from 0.42 (v0.3, all 10 scenes) to 0.00 (0 of 150 clean trials). All 10 scenes are now valid shadow baselines.
2. **The judge notices a shadow only when it is gone.** Hit rate is 0 of 30 at m = 0.2, 0.4 and 0.6, 5 of 30 at m = 0.8 and 30 of 30 at m = 1.0. A shadow at 20% of its normal intensity passes 83% of the time. In v0.3 the lower-magnitude hits (0.4 to 0.5) came from the 4 invalid scenes, which failed whether or not they were mutated.
3. **Roughness splits the corpus in two.** 5 curved subjects (`character`, `chess`, `headphones`, `pendulum`, `vase`) gave 68 of 75 hits. 5 flat-faced subjects (`chair`, `gears`, `lamp`, `tank`, `turbine`) gave 0 of 75. So the hit rate stops at 0.50 and m50 is never reached. The v0.3 value of 0.64 was one cell at 0.60 out of n = 10, which is within noise of 0.50.
4. **Floating detection still depends on absolute gap size.** `chess` and `gears` gave 0 of 15 hits each, as in v0.3. The top hit rate is 0.60 at m = 1.0, against 0.8 in v0.3. Cause not tested: the attached shadows, n = 10 against n = 30, or both.
5. **2 scenes are invalid camera baselines.** The clean `turbine` failed CAM-01 in 15 of 15 trials: a rotor blade tip crosses the top edge of the frame. The clean `chess` failed in 11 of 15: the board's near corner crosses the bottom edge. This is a fixture framing problem, not a judge error. In v0.3 these scenes failed CAM-01 in 0 of 5 and 1 of 5 clean repeats. The v0.4 screenshots were captured again after the lighting change, and the rotor angle at capture time can differ. The valid-baseline table drops these 2 scenes, which gives a false alarm of 0.01 and m50 = 0.663.
6. **Off-target FAILs fell for floating** from 0.29 in v0.3 to 0.22.

## Limits

- The 3 repeats re-judge the same screenshots. They measure the judge's run-to-run variation, not variation between scenes. For between-scene variation the sample size per cell is closer to 10 (see `docs/trial-design.md`).
- m50 uses linear interpolation between grid points. A fitted curve with bootstrap intervals over scenes is the next step.
- `turbine` and `chess` need a wider camera framing before the next run.
- One judge, one prompt, 2 static screenshots.
