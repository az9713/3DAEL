Judged 1200 of 1200 trials. Hit rates have n=30 per cell.

| Operator | Criterion | hit m=0.2 | hit m=0.4 | hit m=0.6 | hit m=0.8 | hit m=1.0 | False alarm (clean) | m50 | Off-target FAIL |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| floating | SPA-01 | 0.17 | 0.43 | 0.50 | 0.57 | 0.60 | 0.00 (n=150) | 0.6 | 0.22 |
| shadow | LGT-01 | 0.00 | 0.00 | 0.00 | 0.17 | 1.00 | 0.00 (n=150) | 0.88 | 0.06 |
| roughness | MAT-01 | 0.27 | 0.50 | 0.50 | 0.50 | 0.50 | 0.02 (n=150) | not reached | 0.04 |
| fov | CAM-01 | 0.13 | 0.13 | 0.37 | 0.90 | 1.00 | 0.18 (n=150) | 0.684 | 0.05 |

Per artifact: hits over mutated trials, then FAILs over clean trials.

| Operator | chair | character | chess | gears | headphones | lamp | pendulum | tank | turbine | vase |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| floating | 12/15, 0/15 | 12/15, 0/15 | 0/15, 0/15 | 0/15, 0/15 | 10/15, 0/15 | 3/15, 0/15 | 12/15, 0/15 | 6/15, 0/15 | 4/15, 0/15 | 9/15, 0/15 |
| shadow | 3/15, 0/15 | 3/15, 0/15 | 6/15, 0/15 | 3/15, 0/15 | 4/15, 0/15 | 3/15, 0/15 | 4/15, 0/15 | 3/15, 0/15 | 3/15, 0/15 | 3/15, 0/15 |
| roughness | 0/15, 0/15 | 12/15, 0/15 | 13/15, 1/15 | 0/15, 0/15 | 13/15, 0/15 | 0/15, 0/15 | 15/15, 2/15 | 0/15, 0/15 | 0/15, 0/15 | 15/15, 0/15 |
| fov | 6/15, 0/15 | 9/15, 0/15 | 8/15, 11/15 | 3/15, 0/15 | 6/15, 0/15 | 9/15, 0/15 | 8/15, 0/15 | 6/15, 0/15 | 15/15, 15/15 | 6/15, 1/15 |

Valid baselines only (clean version FAILs in fewer than half of its repeats):

| Operator | Artifacts kept | False alarm | m50 |
| --- | --- | --- | --- |
| floating | 10 | 0.00 | 0.6 |
| shadow | 10 | 0.00 | 0.88 |
| roughness | 10 | 0.02 | not reached |
| fov | 8 | 0.01 | 0.663 |
