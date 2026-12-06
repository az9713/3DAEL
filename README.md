# 3DAEL — 3D Artifact Evaluation Language

**A shared language for specifying, generating, evaluating and systematically improving AI-generated 3D artifacts.**

[Interactive vocabulary handbook — live website](https://az9713.github.io/3dael/)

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

## Current version: v0.2.0 (experimental)

The standalone HTML handbook contains 262 glossary entries, live search, 12 paired generation and verification prompt examples, source timestamps and a structured judge response contract. Open index.html in any modern browser; no dependencies or build step are required.

## Evaluation laboratory

[Open the interactive defect laboratory](https://az9713.github.io/3dael/lab.html).

The lab covers all twelve dimensions using controlled WebGL scenes, randomized A/B examples, orbit and zoom controls, explicit acceptance criteria, trial scoring and JSON export. The performance case is an intentionally shared frame-pacing demonstration, not an independently attributable A/B benchmark. The examples are teaching fixtures, not validated ground truth for general aesthetic quality. Three.js is loaded from a pinned public CDN; no analytics are used.

- [Artifact specification schema](specifications/artifact.schema.json): machine-readable criteria, evidence types and mandatory gates.
- [Example specification](examples/product-viewer.json): product viewer acceptance contract.
- [Independent verifier instructions](judges/independent-verifier.md): evidence-based verdicts, defect reporting and calibration.

The browser laboratory requires WebGL and access to the CDN. It was loaded and checked in Chromium on 2026-12-05.

## v0.3 mutation harness (experimental)

The harness measures how large a defect must be before a judge detects it. It injects graded defects into running Three.js scenes, captures screenshots, and runs a blind judge. First run: 10 scenes, 4 defect types, 5 magnitudes, 1 judge, 400 trials. [Results and limits](results/README.md). [Trial design](docs/trial-design.md) explains how many judge calls a threshold needs, and the adaptive methods planned for v0.5.

```
python harness/run.py      # capture evidence/ (Playwright + Chromium)
python harness/judge.py    # 400 blind trials via Claude Code (claude -p), resumable
python harness/analyze.py  # results/summary.md
```

### The 10 test scenes

Each scene is one HTML file in `corpus/`. Open it live in the browser (three.js r170 loads from a CDN):

| Scene | Type |
| --- | --- |
| [chair](https://az9713.github.io/3dael/corpus/chair.html) | Product viewer: wooden chair |
| [character](https://az9713.github.io/3dael/corpus/character.html) | Game: idle character with HUD |
| [chess](https://az9713.github.io/3dael/corpus/chess.html) | Game: chess endgame board |
| [gears](https://az9713.github.io/3dael/corpus/gears.html) | Simulation: meshing gears |
| [headphones](https://az9713.github.io/3dael/corpus/headphones.html) | Product viewer: headphones on stand |
| [lamp](https://az9713.github.io/3dael/corpus/lamp.html) | Product viewer: desk lamp |
| [pendulum](https://az9713.github.io/3dael/corpus/pendulum.html) | Simulation: simple pendulum |
| [tank](https://az9713.github.io/3dael/corpus/tank.html) | Game: toy tank |
| [turbine](https://az9713.github.io/3dael/corpus/turbine.html) | Simulation: wind turbine |
| [vase](https://az9713.github.io/3dael/corpus/vase.html) | Showcase: glazed vase |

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
