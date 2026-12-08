# 3DAEL — 3D Artifact Evaluation Language

**A shared language for specifying, generating, evaluating and systematically improving AI-generated 3D artifacts.**

[Interactive vocabulary handbook — live website](https://az9713.github.io/3DAEL/)

`verification/` is the lab regression suite, moved from `3DAEL-verification-harness`. `harness/` is the mutation study (the 400-trial and 1,200-trial runs). `results/v0.3` and `results/v0.4` are those study runs. The README roadmap uses the same numbers for other milestones.

## Command line and MCP

Specification 0.2.1 is available as a command and as an MCP server. From a clone of this repository:

```
python -m pip install -e .
3dael terms framing
3dael check examples/product-viewer.json examples/product-viewer.judge.json
```

`3dael terms` finds glossary ids. `3dael check` validates a specification and a judge record, then applies the door rule. An agent uses the same checks through `python -m threedael.mcp_server`. That process speaks on standard input and output. It does not open a port. Set the host's working directory to this clone. Install steps, every command, and an `mcp.json` example are in [the tools manual](https://az9713.github.io/3DAEL/3dael-tools.html).

## Motivation

AI can generate sophisticated 3D environments, interactive simulations, games and product visualizations. Vague descriptions such as "make it realistic" or "make it beautiful" are difficult to translate into verifiable acceptance criteria. 3DAEL aims to bridge human intent, generation prompts and independent verification using precise domain vocabulary, observable evidence and reproducible tests.

## Inspiration

Inspired by [Arena's video on evaluating 3D artifacts](https://www.youtube.com/watch?v=cL0yhatsxs8). Arena describes a random sample of 600 3D battles reviewed by three AI judges using prompts, screenshots, automated browser checks and recorded votes. Among sampled battles with a winner, visual fidelity was cited in 47%, cohesive art direction in 38%, and UI/HUD/onboarding in 35%. Reasons required agreement from at least two judges and could overlap. These are inferred explanations of preferences, not causal evidence or scoring weights.

3DAEL is an independent project, not affiliated with Arena. Its expanded taxonomy is a proposed working framework, not an official Arena rubric.

## The 12 dimensions

1. Geometry
2. Materials
3. Lighting
4. Composition
5. Art direction
6. Spatial coherence
7. Animation
8. Physical fidelity
9. Interactivity
10. UI and UX
11. Performance
12. Prompt adherence

## Design principles

- Replace vague adjectives with precise diagnostic language.
- Translate intent into observable acceptance criteria.
- Separate generation from independent verification.
- Require evidence; distinguish observations from inferred causes.
- Separate visual plausibility from mathematical and physical accuracy.
- Adapt quality requirements to the artifact category.
- Treat mandatory requirements as acceptance gates.
- Enable iterative improvement and judge calibration.

## Current version: specification 0.2.1, laboratory v0.2.1 (experimental)

The standalone HTML handbook contains 262 glossary entries. Each row has a stable id, such as `geometry.silhouette`. Open index.html in any modern browser; no dependencies or build step are required. The defect laboratory is v0.2.1. The specification and the judge record are also 0.2.1. Roadmap numbers such as v0.3 are not these version strings, and they are not the names of the `results/` folders.

## Evaluation laboratory

[Open the interactive defect laboratory](https://az9713.github.io/3DAEL/lab.html).

The lab is v0.2.1. It covers all twelve dimensions using controlled WebGL scenes, randomized A/B examples, orbit and zoom controls, explicit acceptance criteria, trial scoring and JSON export. The performance case measures A and B one at a time in a single viewport, in a counterbalanced order, and a score for that case waits until the measurement finishes. The layout fits a 390 px-wide screen. The examples are teaching fixtures, not validated ground truth for general aesthetic quality. Three.js is loaded from a pinned public CDN; no analytics are used.

- [Specification schema, 0.2.1](specifications/artifact.schema.json): criteria must cite a glossary id, and a check id must match its dimension.
- [Glossary ids](specifications/glossary.json): 262 terms. Method terms are marked. `ui_ux.visual_hierarchy` aliases `composition.visual_hierarchy`.
- [Judge schema](specifications/judge.schema.json): the only answer sheet.
- [Example specification](examples/product-viewer.json) and [its judge record](examples/product-viewer.judge.json). The category is `product_viewer`.
- [DamagedHelmet specification](examples/damaged-helmet.json): a public glTF sample, not the product viewer.
- [Independent verifier instructions](judges/independent-verifier.md). Check a pair with `python specifications/check_record.py SPEC.json JUDGE.json`.
- [Command line and MCP manual](https://az9713.github.io/3DAEL/3dael-tools.html): install, commands, and how to connect the server. [Run evidence](https://az9713.github.io/3DAEL/3dael-tools-evidence.html). [Practitioner guide](https://az9713.github.io/3DAEL/3dael-practitioner-guide.html).

The browser laboratory requires WebGL and access to the CDN. It was loaded and checked in Chromium on 2026-12-05.

## v0.3 mutation harness (experimental)

The harness measures how large a defect must be before a judge detects it. It injects graded defects into running Three.js scenes, captures screenshots, and runs a blind judge. First run: 10 scenes, 4 defect types, 5 magnitudes, 1 judge, 400 trials. [Results and limits](results/README.md). [Trial design](docs/trial-design.md) explains how many judge calls a threshold needs, and the adaptive methods planned for v0.5.

```
python harness/run.py      # capture evidence/ (Playwright + Chromium)
python harness/judge.py    # 400 blind trials via Claude Code (claude -p), resumable
python harness/analyze.py  # results/summary.md
```

### The 10 test scenes

**How the scenes relate to 3DAEL.** 3DAEL names 12 quality dimensions for 3D web artifacts. A judge, human or AI, grades an artifact against criteria in those dimensions. The question the harness asks is: how large must a defect be before the judge notices it? To answer that, it needs scenes with known quality. These 10 scenes are those scenes. Each one is a small, clean Three.js artifact that passes the 4 criteria below. The harness injects one defect at a time, at 5 sizes, and checks whether the judge catches it.

| 3DAEL dimension | Criterion | The clean scene must show | Injected defect |
| --- | --- | --- | --- |
| 6. Spatial coherence | SPA-01 | The subject rests on the floor | `floating`: lift the subject |
| 3. Lighting | LGT-01 | A clearly visible shadow under the subject | `shadow`: fade the shadow |
| 2. Materials | MAT-01 | Soft, broad highlights, no mirror shine | `roughness`: make the surface glossy |
| 4. Composition | CAM-01 | The whole subject inside the frame | `fov`: zoom the camera in |

The scenes cover 4 artifact types (product viewer, game, simulation, showcase) and different subject shapes, so the results show where a judge's eye depends on the scene and not only on the defect size. In v0.4 every clean scene passed all 4 criteria, so every miss below is a miss of a real defect.

Each link opens the live scene (three.js r170 loads from a CDN). The 4 number columns are the v0.4 catches out of 15 defect trials per scene ([full results](results/v0.4/README.md)).

| Scene | Type | Floating | Shadow | Gloss | Zoom | What the scene shows about the judge |
| --- | --- | --- | --- | --- | --- | --- |
| [chair](https://az9713.github.io/3DAEL/corpus/chair.html) | Product viewer: wooden chair | 12 | 3 | 0 | 6 | Flat wooden faces hide gloss: 0 catches |
| [character](https://az9713.github.io/3DAEL/corpus/character.html) | Game: idle character with HUD | 12 | 3 | 12 | 9 | Curved body shows gloss well |
| [chess](https://az9713.github.io/3DAEL/corpus/chess.html) | Game: chess endgame board | 0 | 6 | 13 | 5 | Short pieces: the lift is too small to see |
| [gears](https://az9713.github.io/3DAEL/corpus/gears.html) | Simulation: meshing gears | 0 | 3 | 0 | 3 | Thin, flat parts: the hardest scene |
| [headphones](https://az9713.github.io/3DAEL/corpus/headphones.html) | Product viewer: headphones on stand | 10 | 4 | 13 | 6 | Curved cups show gloss well |
| [lamp](https://az9713.github.io/3DAEL/corpus/lamp.html) | Product viewer: desk lamp | 3 | 3 | 0 | 9 | Few floating catches (3 of 15); cause not tested |
| [pendulum](https://az9713.github.io/3DAEL/corpus/pendulum.html) | Simulation: simple pendulum | 12 | 4 | 15 | 8 | Sphere bob: every gloss defect caught |
| [tank](https://az9713.github.io/3DAEL/corpus/tank.html) | Game: toy tank | 6 | 3 | 0 | 6 | Box-shaped hull hides gloss |
| [turbine](https://az9713.github.io/3DAEL/corpus/turbine.html) | Simulation: wind turbine | 4 | 3 | 0 | 9 | Tall, thin subject: needed a wider camera in v0.4 |
| [vase](https://az9713.github.io/3DAEL/corpus/vase.html) | Showcase: glazed vase | 9 | 3 | 15 | 6 | Round body: every gloss defect caught |

Read across the Shadow column: the judge caught a faded shadow almost only when it was fully gone. 3 of the 15 trials per scene remove the shadow fully, and 7 of the 10 scenes have exactly 3 catches. Read down the Gloss column: the judge caught 68 of 75 gloss defects on the 5 curved subjects and 0 of 75 on the 5 flat-faced subjects.


## v0.4 scene-aware psychometric analysis

[Scene-aware psychometric analysis — live report](https://az9713.github.io/3DAEL/results/v0.4/psychometrics/report.html) · [Reproducibility package](results/v0.4/psychometrics/README.md)

Offline reanalysis of all 1,200 archived judgments compares pooled and scene-aware models, scene-cluster bootstrap intervals, and leave-one-scene-out predictive performance. It examines the 68/75 curved-subject versus 0/75 flat-faced gloss detections and the implications for independent verification. No new judge calls were made.


## Roadmap

| Version | Planned milestone |
| --- | --- |
| v0.1 | Vocabulary handbook |
| v0.2 | Interactive defect laboratory (experimental; initial implementation) |
| v0.3 | Defect and anti-pattern ontology |
| v0.4 | Machine-readable specification language |
| v0.5 | Generator and verifier agent skills |
| v0.6 | Benchmark corpus and calibrated rubrics |
| v0.7 | Automated browser verification harness |
| v0.8 | Independent multi-model judging ensemble |
| v0.9 | Recursive artifact improvement |
| v1.0 | Integrated 3DAEL framework |

## Architecture

Human intent → specification → generation → independent verification → evidence-based corrective feedback → acceptance or iteration.

## Publication

This repository is designed for static GitHub Pages hosting from the root of the main branch. The handbook uses no external assets or analytics. The laboratory loads a pinned Three.js module from a public CDN.

## Status and contributions

Early-stage research and educational project. The vocabulary is intentionally extensible; proposed metrics and thresholds must be calibrated against representative artifacts. Contributions should include clear definitions, reproducible examples and evidence-backed acceptance criteria. No license has yet been selected.
