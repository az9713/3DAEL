Judged 400 of 400 trials. Hit rates have n=10 per cell.

| Operator | Criterion | hit m=0.2 | hit m=0.4 | hit m=0.6 | hit m=0.8 | hit m=1.0 | False alarm (clean) | m50 | Off-target FAIL |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| floating | SPA-01 | 0.20 | 0.50 | 0.60 | 0.70 | 0.80 | 0.04 (n=50) | 0.44 | 0.29 |
| shadow | LGT-01 | 0.40 | 0.50 | 0.50 | 0.50 | 1.00 | 0.42 (n=50) | 0.884 | 0.01 |
| roughness | MAT-01 | 0.30 | 0.50 | 0.50 | 0.60 | 0.50 | 0.04 (n=50) | 0.64 | 0.14 |
| fov | CAM-01 | 0.10 | 0.10 | 0.50 | 0.90 | 1.00 | 0.06 (n=50) | 0.615 | 0.13 |

Per artifact: hits over mutated trials, then FAILs over clean trials.

| Operator | chair | character | chess | gears | headphones | lamp | pendulum | tank | turbine | vase |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| floating | 3/5, 0/5 | 5/5, 0/5 | 0/5, 2/5 | 0/5, 0/5 | 3/5, 0/5 | 4/5, 0/5 | 4/5, 0/5 | 2/5, 0/5 | 4/5, 0/5 | 3/5, 0/5 |
| shadow | 1/5, 0/5 | 1/5, 0/5 | 4/5, 1/5 | 5/5, 5/5 | 1/5, 0/5 | 5/5, 5/5 | 1/5, 0/5 | 5/5, 5/5 | 5/5, 5/5 | 1/5, 0/5 |
| roughness | 0/5, 0/5 | 4/5, 0/5 | 5/5, 0/5 | 0/5, 0/5 | 4/5, 0/5 | 0/5, 0/5 | 5/5, 2/5 | 1/5, 0/5 | 0/5, 0/5 | 5/5, 0/5 |
| fov | 3/5, 0/5 | 3/5, 0/5 | 2/5, 1/5 | 1/5, 0/5 | 2/5, 0/5 | 3/5, 0/5 | 3/5, 0/5 | 2/5, 0/5 | 5/5, 0/5 | 2/5, 2/5 |

Valid baselines only (clean version FAILs in fewer than half of its repeats):

| Operator | Artifacts kept | False alarm | m50 |
| --- | --- | --- | --- |
| floating | 10 | 0.04 | 0.44 |
| shadow | 6 | 0.03 | 0.884 |
| roughness | 10 | 0.04 | 0.64 |
| fov | 10 | 0.06 | 0.615 |
