# 3DAEL v0.3 results: one judge, 400 blind trials

Run date: 2026-12-05. Judge: Claude Sonnet through Claude Code (`claude -p --model sonnet`), 2 screenshots per trial.
Raw data: `trials_key.json` (hidden labels), `judgments.jsonl` (one verdict set per trial), `summary.md` / `summary.json` (tables).

## Design

- Corpus: 10 single-file Three.js r170 scenes in `corpus/` (3 product viewers, 3 simulations, 3 game scenes, 1 showcase). Claude wrote them as fixtures. They are not Arena builds.
- Injection: `harness/inject.js` is appended to three.module.js. It wraps every `renderer.render()` call, applies the defect, and restores the scene after the frame. No artifact code changes.
- Operators, magnitude m in {0.2, 0.4, 0.6, 0.8, 1.0}:
  - `floating`: lift the subject by m × 0.5 × subject height (target criterion SPA-01).
  - `shadow`: multiply shadow intensity by (1 − m) (LGT-01).
  - `roughness`: multiply subject roughness by (1 − m) (MAT-01).
  - `fov`: multiply camera FOV by (1 − 0.5 m) (CAM-01).
- Trials: 200 mutated (10 scenes × 4 operators × 5 magnitudes) + 200 clean repeats (each scene's clean screenshots judged 20 times), shuffled with seed 3. Each trial folder holds only `a.png` and `b.png`, so the judge cannot see the label.
- Hit = FAIL on the target criterion. False alarm = FAIL on that criterion for a clean trial. m50 = magnitude where the chance-corrected hit rate (h − fa)/(1 − fa) reaches 0.5, by linear interpolation.

## Results

| Operator | Hit rate m=0.2 → 1.0 | False alarm (valid baselines) | m50 (valid baselines) |
| --- | --- | --- | --- |
| floating | 0.2, 0.5, 0.6, 0.7, 0.8 | 0.04 | 0.44 |
| shadow | 0.4, 0.5, 0.5, 0.5, 1.0 (all 10 scenes) | 0.03 (6 scenes) | 0.88 |
| roughness | 0.3, 0.5, 0.5, 0.6, 0.5 | 0.04 | 0.64 |
| fov | 0.1, 0.1, 0.5, 0.9, 1.0 | 0.06 | 0.62 |

Findings:

1. **4 of 10 scenes are invalid shadow baselines.** The judge FAILed LGT-01 on the clean `gears`, `lamp`, `tank` and `turbine` scenes in 5 of 5 repeats. These scenes cast shadows, but the shadows are small, far from the subject, or hidden under it. Across all 10 scenes the shadow false-alarm rate is 0.42. A defect fixture must pass its own criterion when clean. The harness now reports this check per scene.
2. **The judge detects shadow loss only when the shadow is gone.** On the 6 valid scenes, m50 = 0.88: a shadow at 20% of its normal intensity still passes.
3. **Roughness detection depends on geometry, not on the judge alone.** The judge detected 0 of 5 roughness mutations on `chair`, `gears`, `lamp` and `turbine`. Those subjects are mostly flat faces. A directional light makes a mirror highlight on a flat face only at one angle, so at the fixed camera no highlight change is visible. The curved subjects (`vase`, `chess`, `pendulum`, `character`, `headphones`) gave 23 of 25 hits.
4. **Floating detection depends on absolute gap size.** The offset scales with subject height, so `chess` (0.05 units at m=0.2) and `gears` (0.03 units) gave 0 of 5 hits each. Magnitude must be in screen pixels, not scene units, for thresholds to compare across scenes.
5. **Mutations leak into other criteria.** 29% of floating trials also FAILed another criterion. Example: lifting the chair pushed its backrest out of the frame, so CAM-01 failed too.

## Limits

- n = 10 per (operator, magnitude) cell. A 0.5 hit rate at n = 10 has a 95% interval of about 0.19–0.81. The m50 values are first estimates, not precise thresholds.
- Clean repeats re-judge identical images, so the false-alarm rate measures the judge's run-to-run variation on 10 images, not variation across many scenes.
- One judge, one prompt, 2 static screenshots. No interaction, no video.
- The fixtures are simple primitives. Real generated artifacts have more clutter, and the subject heuristic is untested on them (all 10 fixtures tag `userData.subject`).

## Next steps that these results point to

1. Add a baseline gate: drop or fix a fixture if its clean version fails the criterion. Fix the 4 shadow scenes.
2. Express each magnitude as a measured screen-space quantity (gap in pixels, highlight size, clipped area %), using the `scene_state` capture.
3. Add camera variety for materials (2–3 views), so flat subjects can show highlights.
4. Raise n to 30 per cell and add a second judge model.
