# Trial design: how many judge calls a threshold needs

This note explains the size of the v0.4 run (1,200 judge calls), what that size buys, and the cheaper adaptive designs planned for v0.5. Use it before you plan any new judge run.

## 1. Where 1,200 comes from

The v0.4 run uses the same grid as v0.3, with 3 repeats instead of 1 (`python harness/judge.py --reps 3 --run v0.4`).

| Factor | Count | Source |
| --- | --- | --- |
| Scenes | 10 | `corpus/*.html` |
| Defect operators | 4 | `floating`, `shadow`, `roughness`, `fov` (`OPS` in `harness/judge.py`) |
| Magnitudes per operator | 5 | m = 0.2, 0.4, 0.6, 0.8, 1.0 (`MAGS`) |
| Repeats | 3 | `--reps 3` |
| Mutated trials | 10 × 4 × 5 × 3 = 600 | one per (scene, operator, magnitude, repeat) |
| Clean trials | 600 | one clean trial paired with each mutated trial |
| **Total judge calls** | **1,200** | `results/v0.4/trials_key.json` has 1,200 entries |

Per operator, this gives 30 trials in each of the 5 magnitude cells (10 scenes × 3 repeats), plus 150 clean trials for the false-alarm rate. v0.3 used `--reps 1`: 10 trials per cell and 400 calls in total.

**Caveat on "30".** The 30 trials in a cell are 10 scenes × 3 repeats of the same screenshots. A repeat measures only the judge's run-to-run variation. It does not add a new scene. For variation across scenes, the effective sample is closer to 10 than to 30. More scenes, not more repeats, is the way to reduce that part of the error.

## 2. What n buys: interval width

The error on a detection rate p from n independent trials shrinks as 1/√n. Going from n = 10 to n = 30 makes the interval about √3 ≈ 1.7 times narrower.

95% Wilson score intervals, computed for this note:

| Observed | n = 10 | n = 30 |
| --- | --- | --- |
| 50% detected | 24% to 76% (5/10) | 33% to 67% (15/30) |
| 10% detected | 2% to 40% (1/10) | 4% to 26% (3/30) |
| 0% detected | 0% to 28% (0/10) | 0% to 11% (0/30) |

`results/README.md` (v0.3) gives 19% to 81% for 5/10. That figure is the exact (Clopper-Pearson) interval, which is wider than the Wilson interval. Both say the same thing: at n = 10, a cell rate is a first estimate only.

## 3. Why an even grid wastes calls

The grid puts the same number of trials at every magnitude. Most cells are far from the threshold: at m = 1.0 the judge detects almost every defect, and at m = 0.2 it misses most of them. A trial in those cells adds little information about where detection crosses 50%. The trials near the threshold carry most of the information, and the grid gives them only 1/5 of the budget.

Also, `harness/analyze.py` estimates m50 by linear interpolation between neighbouring cells. That uses only the 2 cells around the crossing and ignores the rest of the data.

## 4. Better: fit one psychometric curve per operator

Fit one curve of detection probability against magnitude to all mutated trials of an operator at once:

```
P(FAIL | m) = γ + (1 − γ − λ) · 1 / (1 + exp(−(m − α) / β))
```

- γ (guess rate) = the false-alarm rate, estimated from the clean trials.
- λ (lapse rate) = misses at large m. Fix it at a small value such as 0.02, or fit it.
- α = the threshold (the midpoint of the corrected curve). β = the slope.

Estimate α and β by maximum likelihood over the individual trials, with a binomial likelihood. Get a confidence interval for α by bootstrap: resample scenes, not single trials, because trials from one scene are correlated. All trials then contribute to α, so its interval is narrower than interpolation gives for the same number of calls. This needs no new judge calls: it can be run on the v0.3 and v0.4 data now.

## 5. Best: choose each magnitude adaptively

Adaptive methods from psychophysics choose the next magnitude from the answers so far, so most trials land near the threshold:

- **QUEST** (Watson and Pelli, 1983) keeps a Bayesian posterior over the threshold. It places each next trial at the current best estimate.
- **Psi method** (Kontsevich and Tyler, 1999) keeps a posterior over both threshold and slope. It chooses the next magnitude that minimizes the expected entropy of that posterior.

Both need a continuous magnitude, which `harness/inject.js` already supports: m can be any value in [0, 1]. The usual claim is that adaptive methods reach the same precision with several times fewer trials than an even grid. For this harness, a plausible target is 3 to 4 times fewer: roughly 300 to 400 calls instead of 1,200. **This saving is an estimate, not a measurement.** Section 6 says how to measure it.

Two limits:
- Adaptive trials are sequential: each trial depends on the result before it. Run one adaptive track per (scene, operator) and run the tracks in parallel.
- The false-alarm rate still needs clean trials. Mix them in at random, for example 1 in 4, so the judge cannot learn that every trial has a defect.

## 6. Plan

1. **v0.4 (running now):** finish the 1,200-call grid run on the corrected scenes, and keep it as the reference dataset.
2. **Next, no new calls:** add the pooled logistic fit (section 4) to `harness/analyze.py`. Report α with bootstrap intervals for v0.3 and v0.4.
3. **v0.5:** add a Psi or QUEST mode to `harness/judge.py` and make it the default. Run it with a fixed budget, for example 300 to 400 calls.
4. **Validate:** compare the v0.5 adaptive thresholds with the v0.4 reference thresholds. Adaptive becomes the default only if its α falls inside the reference interval for all 4 operators. Record the actual saving in calls.

## References

- Wilson, E. B. (1927). Probable inference, the law of succession, and statistical inference. *Journal of the American Statistical Association*, 22, 209–212.
- Watson, A. B., and Pelli, D. G. (1983). QUEST: A Bayesian adaptive psychometric method. *Perception & Psychophysics*, 33, 113–120.
- Kontsevich, L. L., and Tyler, C. W. (1999). Bayesian adaptive estimation of psychometric slope and threshold. *Vision Research*, 39, 2729–2737.
- Wichmann, F. A., and Hill, N. J. (2001). The psychometric function: I. Fitting, sampling, and goodness of fit. *Perception & Psychophysics*, 63, 1293–1313.
