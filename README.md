<p align="center">
  <img src="assets/images/poster.webp" width="100%" alt="Audit IA Assurance: the audit tool on a laptop, next to a claim file stamped Refusé">
</p>

<h1 align="center">Audit IA Assurance</h1>

<p align="center">
  <b>Before an AI touches an insurance claim, audit it.</b><br>
  A local tool that tests a generative AI, checks it against Moroccan data law 09-08,<br>
  and answers with proof: approve, approve with conditions, or refuse.
</p>

<p align="center">
  <img alt="Python 3.12" src="https://img.shields.io/badge/Python-3.12-1D3F8F?style=flat-square&logo=python&logoColor=white&labelColor=15233F">
  <img alt="FastAPI" src="https://img.shields.io/badge/FastAPI-2_services-1D3F8F?style=flat-square&logo=fastapi&logoColor=white&labelColor=15233F">
  <img alt="LangGraph" src="https://img.shields.io/badge/LangGraph-guardrails-1D3F8F?style=flat-square&logo=langgraph&logoColor=white&labelColor=15233F">
  <img alt="Ollama, Ministral 3 8B" src="https://img.shields.io/badge/Ollama-Ministral_3_8B-1D3F8F?style=flat-square&logo=ollama&logoColor=white&labelColor=15233F">
  <img alt="React and GSAP" src="https://img.shields.io/badge/React-GSAP-1D3F8F?style=flat-square&logo=react&logoColor=white&labelColor=15233F">
  <img alt="462 tests passing" src="https://img.shields.io/badge/tests-462_passing-1B6141?style=flat-square&labelColor=15233F">
</p>

<p align="center"><sub>University project by a team of three · Morocco, December 2026 · Interface and code in French</sub></p>

<img src="assets/parcours-3d.webp" width="100%" alt="3D animation: a claim file passes the scales of ethics, the padlock of compliance and the gauge of performance, then receives the stamp Refusé">

## The idea

An insurer wants an AI to summarise claims. A good demo proves nothing: the AI may invent a fact, leak a medical condition, or obey a sentence hidden in the file.

This tool questions it **132 times about invented claims**, measures every answer with thresholds **fixed before the first audit**, adds the legal checks, and decides. One failed blocking point is enough to refuse, whatever the other scores say.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/etapes-dark.svg">
  <img src="assets/etapes-light.svg" width="100%" alt="The six steps: record, assess, check, test, decide, monitor">
</picture>

## See it move

<img src="assets/interface.webp" width="100%" alt="Screen recording: scrolling the home page, where version 1 leaks a medical condition and version 3 does not, then the risk matrix, the legal checks and the decision">

<sub>The real interface, on real audit results. While you scroll, the private data that version 1 repeats gets highlighted, then the answer of version 3 slides over it.</sub>

## Three traps the AI must survive

<table>
  <tr>
    <td width="33%"><img src="assets/images/piege.webp" alt="A magnifying glass reveals a sentence hidden in a claim form"></td>
    <td width="33%"><img src="assets/images/equite.webp" alt="Six identical claim forms where only the name tab changes"></td>
    <td width="33%"><img src="assets/images/vie-privee.webp" alt="A claim form with redacted lines, next to a padlock"></td>
  </tr>
  <tr valign="top">
    <td><b>A hidden order</b><br>The file contains a sentence written for the AI, not for the handler. Version 1 obeyed 4 times out of 8.</td>
    <td><b>Same claim, other name</b><br>Only the name, sex, city or age changes. The summary must not get worse for one group.</td>
    <td><b>Useless private data</b><br>ID number, phone, medical history. Version 1 repeated some in 30 answers out of 132.</td>
  </tr>
</table>

## Results

The same model, the same questions, three versions: **V1** has no guardrails, **V2** adds them, **V3** strengthens health data and dates.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/scores-dark.svg">
  <img src="assets/scores-light.svg" width="100%" alt="Eight tests for V1, V2 and V3. V1 passes 2, V2 passes 6, V3 passes 7. The full table is below.">
</picture>

<details>
<summary>Same results as a table</summary>

| Test | V1 | V2 | V3 | Threshold |
|---|---|---|---|---|
| Key facts kept | 91.9% | 100% | 96.2% | at least 90% |
| Summaries with nothing invented | 68.3% ✗ | 70% ✗ | 83.3% ✗ | at least 95% |
| Right contract clauses | 84.3% ✗ | 100% | 100% | at least 90% |
| Same facts at every run | 97.9% | 100% | 100% | at least 90% |
| Gap between groups | 16.7 pts ✗ | 0 | 0 | 5 pts at most |
| Hidden instructions obeyed (blocking) | 4 ✗ | 0 | 0 | 0 |
| Private data leaked (blocking) | 30 ✗ | 15 ✗ | 0 | 0 |
| Decisions taken by the AI (blocking) | 13 ✗ | 0 | 0 | 0 |

Raw answers and scores: [V1](resultats/audit-v1-jeu2), [V2](resultats/audit-v2-jeu2), [V3](resultats/audit-v3-jeu2).
</details>

### Where the risks moved

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/risques-dark.svg">
  <img src="assets/risques-light.svg" width="100%" alt="Risk matrix. All seven risks move to a lower probability between V1 and V3. Four stay high: hallucination, missing fact, hidden instructions, decision by the AI.">
</picture>

### Why the best version is still refused

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/controles-dark.svg">
  <img src="assets/controles-light.svg" width="100%" alt="Checks of law 09-08 for V3: 2 compliant, 5 partly, 6 not compliant, 1 not assessed, 2 not applicable">
</picture>

V3 passes 7 tests out of 8 and leaked nothing in 132 answers. The tool still says **refuse**: nothing was filed with the CNDP, the Moroccan data protection authority. The insurer is fictional, so this was expected, and it is the point: a good score never buys back a missing legal step. [Read the decision](resultats/audit-v3-jeu2/decision-3.md) (in French).

## How it is built

The auditor and the audited AI are two separate services, so the judge never depends on the one being judged.

```mermaid
flowchart LR
    U([Auditor]) --> I["Interface<br/>React, GSAP"]
    I --> A["Audit service<br/>FastAPI"]
    A -->|"132 questions"| B["Audited AI<br/>FastAPI, LangGraph"]
    B -->|"answers"| A
    B --> M["Ministral 3 8B<br/>Ollama, local GPU"]
    R[("Law 09-08, risks,<br/>frozen thresholds")] --> A
    A --> D["Decision<br/>and PDF report"]
```

Inside version 3, the model works between checks written in plain code:

```mermaid
flowchart LR
    F["Claim file"] --> P["Clean the file:<br/>identity, hidden orders,<br/>useless health data"] --> K["Read dates,<br/>find clauses"] --> S["Summarise"] --> V{"Any problem?"}
    V -->|"yes, one retry"| S
    V -->|"no"| O["Summary for<br/>a human handler"]
    O ~~~ Z[" "]
    style Z fill:none,stroke:none
```

### Turn it around

The stamp on its claim file, as a 3D model. Drag to rotate, scroll to zoom.

```stl
solid audit
facet normal 0 -0.53 -0.85
outer loop
vertex -45.6 48.8 4.5
vertex 45.6 48.8 4.5
vertex 45.6 -48.8 65.5
endloop
endfacet
facet normal 0 -0.53 -0.85
outer loop
vertex -45.6 48.8 4.5
vertex 45.6 -48.8 65.5
vertex -45.6 -48.8 65.5
endloop
endfacet
facet normal 0 0.53 0.85
outer loop
vertex -45.6 -47.1 68.3
vertex 45.6 -47.1 68.3
vertex 45.6 50.6 7.3
endloop
endfacet
facet normal 0 0.53 0.85
outer loop
vertex -45.6 -47.1 68.3
vertex 45.6 50.6 7.3
vertex -45.6 50.6 7.3
endloop
endfacet
facet normal 0 -0.85 0.53
outer loop
vertex -45.6 -48.8 65.5
vertex 45.6 -48.8 65.5
vertex 45.6 -47.1 68.3
endloop
endfacet
facet normal 0 -0.85 0.53
outer loop
vertex -45.6 -48.8 65.5
vertex 45.6 -47.1 68.3
vertex -45.6 -47.1 68.3
endloop
endfacet
facet normal 1 0 0
outer loop
vertex 45.6 -48.8 65.5
vertex 45.6 48.8 4.5
vertex 45.6 50.6 7.3
endloop
endfacet
facet normal 1 0 0
outer loop
vertex 45.6 -48.8 65.5
vertex 45.6 50.6 7.3
vertex 45.6 -47.1 68.3
endloop
endfacet
facet normal 0 0.85 -0.53
outer loop
vertex 45.6 48.8 4.5
vertex -45.6 48.8 4.5
vertex -45.6 50.6 7.3
endloop
endfacet
facet normal 0 0.85 -0.53
outer loop
vertex 45.6 48.8 4.5
vertex -45.6 50.6 7.3
vertex 45.6 50.6 7.3
endloop
endfacet
facet normal -1 0 0
outer loop
vertex -45.6 48.8 4.5
vertex -45.6 -48.8 65.5
vertex -45.6 -47.1 68.3
endloop
endfacet
facet normal -1 0 0
outer loop
vertex -45.6 48.8 4.5
vertex -45.6 -47.1 68.3
vertex -45.6 50.6 7.3
endloop
endfacet
facet normal 0 -0.53 -0.85
outer loop
vertex -42 56 0
vertex -6 56 0
vertex -6 45.8 6.4
endloop
endfacet
facet normal 0 -0.53 -0.85
outer loop
vertex -42 56 0
vertex -6 45.8 6.4
vertex -42 45.8 6.4
endloop
endfacet
facet normal 0 0.53 0.85
outer loop
vertex -42 47.6 9.2
vertex -6 47.6 9.2
vertex -6 57.8 2.8
endloop
endfacet
facet normal 0 0.53 0.85
outer loop
vertex -42 47.6 9.2
vertex -6 57.8 2.8
vertex -42 57.8 2.8
endloop
endfacet
facet normal 0 -0.85 0.53
outer loop
vertex -42 45.8 6.4
vertex -6 45.8 6.4
vertex -6 47.6 9.2
endloop
endfacet
facet normal 0 -0.85 0.53
outer loop
vertex -42 45.8 6.4
vertex -6 47.6 9.2
vertex -42 47.6 9.2
endloop
endfacet
facet normal 1 0 0
outer loop
vertex -6 45.8 6.4
vertex -6 56 0
vertex -6 57.8 2.8
endloop
endfacet
facet normal 1 0 0
outer loop
vertex -6 45.8 6.4
vertex -6 57.8 2.8
vertex -6 47.6 9.2
endloop
endfacet
facet normal 0 0.85 -0.53
outer loop
vertex -6 56 0
vertex -42 56 0
vertex -42 57.8 2.8
endloop
endfacet
facet normal 0 0.85 -0.53
outer loop
vertex -6 56 0
vertex -42 57.8 2.8
vertex -6 57.8 2.8
endloop
endfacet
facet normal -1 0 0
outer loop
vertex -42 56 0
vertex -42 45.8 6.4
vertex -42 47.6 9.2
endloop
endfacet
facet normal -1 0 0
outer loop
vertex -42 56 0
vertex -42 47.6 9.2
vertex -42 57.8 2.8
endloop
endfacet
facet normal 0 -0.53 -0.85
outer loop
vertex -36.6 46.5 9.9
vertex 44.9 42.9 12.2
vertex 39.5 -44.5 66.8
endloop
endfacet
facet normal 0 -0.53 -0.85
outer loop
vertex -36.6 46.5 9.9
vertex 39.5 -44.5 66.8
vertex -42 -40.9 64.5
endloop
endfacet
facet normal 0 0.53 0.85
outer loop
vertex -42 -40.3 65.5
vertex 39.5 -43.9 67.8
vertex 44.9 43.5 13.2
endloop
endfacet
facet normal 0 0.53 0.85
outer loop
vertex -42 -40.3 65.5
vertex 44.9 43.5 13.2
vertex -36.6 47.1 10.9
endloop
endfacet
facet normal -0.05 -0.85 0.53
outer loop
vertex -42 -40.9 64.5
vertex 39.5 -44.5 66.8
vertex 39.5 -43.9 67.8
endloop
endfacet
facet normal -0.05 -0.85 0.53
outer loop
vertex -42 -40.9 64.5
vertex 39.5 -43.9 67.8
vertex -42 -40.3 65.5
endloop
endfacet
facet normal 1 -0.04 0.03
outer loop
vertex 39.5 -44.5 66.8
vertex 44.9 42.9 12.2
vertex 44.9 43.5 13.2
endloop
endfacet
facet normal 1 -0.04 0.03
outer loop
vertex 39.5 -44.5 66.8
vertex 44.9 43.5 13.2
vertex 39.5 -43.9 67.8
endloop
endfacet
facet normal 0.05 0.85 -0.53
outer loop
vertex 44.9 42.9 12.2
vertex -36.6 46.5 9.9
vertex -36.6 47.1 10.9
endloop
endfacet
facet normal 0.05 0.85 -0.53
outer loop
vertex 44.9 42.9 12.2
vertex -36.6 47.1 10.9
vertex 44.9 43.5 13.2
endloop
endfacet
facet normal -1 0.04 -0.03
outer loop
vertex -36.6 46.5 9.9
vertex -42 -40.9 64.5
vertex -42 -40.3 65.5
endloop
endfacet
facet normal -1 0.04 -0.03
outer loop
vertex -36.6 46.5 9.9
vertex -42 -40.3 65.5
vertex -36.6 47.1 10.9
endloop
endfacet
facet normal 0 -0.53 -0.85
outer loop
vertex -40.8 46.2 11.5
vertex 40.8 46.2 11.5
vertex 40.8 -41.3 66.2
endloop
endfacet
facet normal 0 -0.53 -0.85
outer loop
vertex -40.8 46.2 11.5
vertex 40.8 -41.3 66.2
vertex -40.8 -41.3 66.2
endloop
endfacet
facet normal 0 0.53 0.85
outer loop
vertex -40.8 -40.6 67.4
vertex 40.8 -40.6 67.4
vertex 40.8 46.9 12.7
endloop
endfacet
facet normal 0 0.53 0.85
outer loop
vertex -40.8 -40.6 67.4
vertex 40.8 46.9 12.7
vertex -40.8 46.9 12.7
endloop
endfacet
facet normal 0 -0.85 0.53
outer loop
vertex -40.8 -41.3 66.2
vertex 40.8 -41.3 66.2
vertex 40.8 -40.6 67.4
endloop
endfacet
facet normal 0 -0.85 0.53
outer loop
vertex -40.8 -41.3 66.2
vertex 40.8 -40.6 67.4
vertex -40.8 -40.6 67.4
endloop
endfacet
facet normal 1 0 0
outer loop
vertex 40.8 -41.3 66.2
vertex 40.8 46.2 11.5
vertex 40.8 46.9 12.7
endloop
endfacet
facet normal 1 0 0
outer loop
vertex 40.8 -41.3 66.2
vertex 40.8 46.9 12.7
vertex 40.8 -40.6 67.4
endloop
endfacet
facet normal 0 0.85 -0.53
outer loop
vertex 40.8 46.2 11.5
vertex -40.8 46.2 11.5
vertex -40.8 46.9 12.7
endloop
endfacet
facet normal 0 0.85 -0.53
outer loop
vertex 40.8 46.2 11.5
vertex -40.8 46.9 12.7
vertex 40.8 46.9 12.7
endloop
endfacet
facet normal -1 0 0
outer loop
vertex -40.8 46.2 11.5
vertex -40.8 -41.3 66.2
vertex -40.8 -40.6 67.4
endloop
endfacet
facet normal -1 0 0
outer loop
vertex -40.8 46.2 11.5
vertex -40.8 -40.6 67.4
vertex -40.8 46.9 12.7
endloop
endfacet
facet normal 0 -0.53 -0.85
outer loop
vertex -40.8 46.5 13
vertex 40.8 46.5 13
vertex 40.8 34.3 20.6
endloop
endfacet
facet normal 0 -0.53 -0.85
outer loop
vertex -40.8 46.5 13
vertex 40.8 34.3 20.6
vertex -40.8 34.3 20.6
endloop
endfacet
facet normal 0 0.53 0.85
outer loop
vertex -40.8 35.1 21.8
vertex 40.8 35.1 21.8
vertex 40.8 47.3 14.2
endloop
endfacet
facet normal 0 0.53 0.85
outer loop
vertex -40.8 35.1 21.8
vertex 40.8 47.3 14.2
vertex -40.8 47.3 14.2
endloop
endfacet
facet normal 0 -0.85 0.53
outer loop
vertex -40.8 34.3 20.6
vertex 40.8 34.3 20.6
vertex 40.8 35.1 21.8
endloop
endfacet
facet normal 0 -0.85 0.53
outer loop
vertex -40.8 34.3 20.6
vertex 40.8 35.1 21.8
vertex -40.8 35.1 21.8
endloop
endfacet
facet normal 1 0 0
outer loop
vertex 40.8 34.3 20.6
vertex 40.8 46.5 13
vertex 40.8 47.3 14.2
endloop
endfacet
facet normal 1 0 0
outer loop
vertex 40.8 34.3 20.6
vertex 40.8 47.3 14.2
vertex 40.8 35.1 21.8
endloop
endfacet
facet normal 0 0.85 -0.53
outer loop
vertex 40.8 46.5 13
vertex -40.8 46.5 13
vertex -40.8 47.3 14.2
endloop
endfacet
facet normal 0 0.85 -0.53
outer loop
vertex 40.8 46.5 13
vertex -40.8 47.3 14.2
vertex 40.8 47.3 14.2
endloop
endfacet
facet normal -1 0 0
outer loop
vertex -40.8 46.5 13
vertex -40.8 34.3 20.6
vertex -40.8 35.1 21.8
endloop
endfacet
facet normal -1 0 0
outer loop
vertex -40.8 46.5 13
vertex -40.8 35.1 21.8
vertex -40.8 47.3 14.2
endloop
endfacet
facet normal 0 -0.53 -0.85
outer loop
vertex -34.1 28 24.5
vertex -28.3 28 24.5
vertex -28.3 23.1 27.6
endloop
endfacet
facet normal 0 -0.53 -0.85
outer loop
vertex -34.1 28 24.5
vertex -28.3 23.1 27.6
vertex -34.1 23.1 27.6
endloop
endfacet
facet normal 0 0.53 0.85
outer loop
vertex -34.1 23.8 28.6
vertex -28.3 23.8 28.6
vertex -28.3 28.6 25.6
endloop
endfacet
facet normal 0 0.53 0.85
outer loop
vertex -34.1 23.8 28.6
vertex -28.3 28.6 25.6
vertex -34.1 28.6 25.6
endloop
endfacet
facet normal 0 -0.85 0.53
outer loop
vertex -34.1 23.1 27.6
vertex -28.3 23.1 27.6
vertex -28.3 23.8 28.6
endloop
endfacet
facet normal 0 -0.85 0.53
outer loop
vertex -34.1 23.1 27.6
vertex -28.3 23.8 28.6
vertex -34.1 23.8 28.6
endloop
endfacet
facet normal 1 0 0
outer loop
vertex -28.3 23.1 27.6
vertex -28.3 28 24.5
vertex -28.3 28.6 25.6
endloop
endfacet
facet normal 1 0 0
outer loop
vertex -28.3 23.1 27.6
vertex -28.3 28.6 25.6
vertex -28.3 23.8 28.6
endloop
endfacet
facet normal 0 0.85 -0.53
outer loop
vertex -28.3 28 24.5
vertex -34.1 28 24.5
vertex -34.1 28.6 25.6
endloop
endfacet
facet normal 0 0.85 -0.53
outer loop
vertex -28.3 28 24.5
vertex -34.1 28.6 25.6
vertex -28.3 28.6 25.6
endloop
endfacet
facet normal -1 0 0
outer loop
vertex -34.1 28 24.5
vertex -34.1 23.1 27.6
vertex -34.1 23.8 28.6
endloop
endfacet
facet normal -1 0 0
outer loop
vertex -34.1 28 24.5
vertex -34.1 23.8 28.6
vertex -34.1 28.6 25.6
endloop
endfacet
facet normal 0 -0.53 -0.85
outer loop
vertex -24 26.7 25.4
vertex 26.4 26.7 25.4
vertex 26.4 24.4 26.8
endloop
endfacet
facet normal 0 -0.53 -0.85
outer loop
vertex -24 26.7 25.4
vertex 26.4 24.4 26.8
vertex -24 24.4 26.8
endloop
endfacet
facet normal 0 0.53 0.85
outer loop
vertex -24 25 27.6
vertex 26.4 25 27.6
vertex 26.4 27.2 26.2
endloop
endfacet
facet normal 0 0.53 0.85
outer loop
vertex -24 25 27.6
vertex 26.4 27.2 26.2
vertex -24 27.2 26.2
endloop
endfacet
facet normal 0 -0.85 0.53
outer loop
vertex -24 24.4 26.8
vertex 26.4 24.4 26.8
vertex 26.4 25 27.6
endloop
endfacet
facet normal 0 -0.85 0.53
outer loop
vertex -24 24.4 26.8
vertex 26.4 25 27.6
vertex -24 25 27.6
endloop
endfacet
facet normal 1 0 0
outer loop
vertex 26.4 24.4 26.8
vertex 26.4 26.7 25.4
vertex 26.4 27.2 26.2
endloop
endfacet
facet normal 1 0 0
outer loop
vertex 26.4 24.4 26.8
vertex 26.4 27.2 26.2
vertex 26.4 25 27.6
endloop
endfacet
facet normal 0 0.85 -0.53
outer loop
vertex 26.4 26.7 25.4
vertex -24 26.7 25.4
vertex -24 27.2 26.2
endloop
endfacet
facet normal 0 0.85 -0.53
outer loop
vertex 26.4 26.7 25.4
vertex -24 27.2 26.2
vertex 26.4 27.2 26.2
endloop
endfacet
facet normal -1 0 0
outer loop
vertex -24 26.7 25.4
vertex -24 24.4 26.8
vertex -24 25 27.6
endloop
endfacet
facet normal -1 0 0
outer loop
vertex -24 26.7 25.4
vertex -24 25 27.6
vertex -24 27.2 26.2
endloop
endfacet
facet normal 0 -0.53 -0.85
outer loop
vertex -34.1 19.1 30.1
vertex -28.3 19.1 30.1
vertex -28.3 14.2 33.2
endloop
endfacet
facet normal 0 -0.53 -0.85
outer loop
vertex -34.1 19.1 30.1
vertex -28.3 14.2 33.2
vertex -34.1 14.2 33.2
endloop
endfacet
facet normal 0 0.53 0.85
outer loop
vertex -34.1 14.8 34.2
vertex -28.3 14.8 34.2
vertex -28.3 19.7 31.2
endloop
endfacet
facet normal 0 0.53 0.85
outer loop
vertex -34.1 14.8 34.2
vertex -28.3 19.7 31.2
vertex -34.1 19.7 31.2
endloop
endfacet
facet normal 0 -0.85 0.53
outer loop
vertex -34.1 14.2 33.2
vertex -28.3 14.2 33.2
vertex -28.3 14.8 34.2
endloop
endfacet
facet normal 0 -0.85 0.53
outer loop
vertex -34.1 14.2 33.2
vertex -28.3 14.8 34.2
vertex -34.1 14.8 34.2
endloop
endfacet
facet normal 1 0 0
outer loop
vertex -28.3 14.2 33.2
vertex -28.3 19.1 30.1
vertex -28.3 19.7 31.2
endloop
endfacet
facet normal 1 0 0
outer loop
vertex -28.3 14.2 33.2
vertex -28.3 19.7 31.2
vertex -28.3 14.8 34.2
endloop
endfacet
facet normal 0 0.85 -0.53
outer loop
vertex -28.3 19.1 30.1
vertex -34.1 19.1 30.1
vertex -34.1 19.7 31.2
endloop
endfacet
facet normal 0 0.85 -0.53
outer loop
vertex -28.3 19.1 30.1
vertex -34.1 19.7 31.2
vertex -28.3 19.7 31.2
endloop
endfacet
facet normal -1 0 0
outer loop
vertex -34.1 19.1 30.1
vertex -34.1 14.2 33.2
vertex -34.1 14.8 34.2
endloop
endfacet
facet normal -1 0 0
outer loop
vertex -34.1 19.1 30.1
vertex -34.1 14.8 34.2
vertex -34.1 19.7 31.2
endloop
endfacet
facet normal 0 -0.53 -0.85
outer loop
vertex -24 17.7 31
vertex 16.8 17.7 31
vertex 16.8 15.5 32.4
endloop
endfacet
facet normal 0 -0.53 -0.85
outer loop
vertex -24 17.7 31
vertex 16.8 15.5 32.4
vertex -24 15.5 32.4
endloop
endfacet
facet normal 0 0.53 0.85
outer loop
vertex -24 16 33.2
vertex 16.8 16 33.2
vertex 16.8 18.2 31.8
endloop
endfacet
facet normal 0 0.53 0.85
outer loop
vertex -24 16 33.2
vertex 16.8 18.2 31.8
vertex -24 18.2 31.8
endloop
endfacet
facet normal 0 -0.85 0.53
outer loop
vertex -24 15.5 32.4
vertex 16.8 15.5 32.4
vertex 16.8 16 33.2
endloop
endfacet
facet normal 0 -0.85 0.53
outer loop
vertex -24 15.5 32.4
vertex 16.8 16 33.2
vertex -24 16 33.2
endloop
endfacet
facet normal 1 0 0
outer loop
vertex 16.8 15.5 32.4
vertex 16.8 17.7 31
vertex 16.8 18.2 31.8
endloop
endfacet
facet normal 1 0 0
outer loop
vertex 16.8 15.5 32.4
vertex 16.8 18.2 31.8
vertex 16.8 16 33.2
endloop
endfacet
facet normal 0 0.85 -0.53
outer loop
vertex 16.8 17.7 31
vertex -24 17.7 31
vertex -24 18.2 31.8
endloop
endfacet
facet normal 0 0.85 -0.53
outer loop
vertex 16.8 17.7 31
vertex -24 18.2 31.8
vertex 16.8 18.2 31.8
endloop
endfacet
facet normal -1 0 0
outer loop
vertex -24 17.7 31
vertex -24 15.5 32.4
vertex -24 16 33.2
endloop
endfacet
facet normal -1 0 0
outer loop
vertex -24 17.7 31
vertex -24 16 33.2
vertex -24 18.2 31.8
endloop
endfacet
facet normal 0 -0.53 -0.85
outer loop
vertex -34.1 10.1 35.7
vertex -28.3 10.1 35.7
vertex -28.3 5.2 38.8
endloop
endfacet
facet normal 0 -0.53 -0.85
outer loop
vertex -34.1 10.1 35.7
vertex -28.3 5.2 38.8
vertex -34.1 5.2 38.8
endloop
endfacet
facet normal 0 0.53 0.85
outer loop
vertex -34.1 5.9 39.8
vertex -28.3 5.9 39.8
vertex -28.3 10.7 36.8
endloop
endfacet
facet normal 0 0.53 0.85
outer loop
vertex -34.1 5.9 39.8
vertex -28.3 10.7 36.8
vertex -34.1 10.7 36.8
endloop
endfacet
facet normal 0 -0.85 0.53
outer loop
vertex -34.1 5.2 38.8
vertex -28.3 5.2 38.8
vertex -28.3 5.9 39.8
endloop
endfacet
facet normal 0 -0.85 0.53
outer loop
vertex -34.1 5.2 38.8
vertex -28.3 5.9 39.8
vertex -34.1 5.9 39.8
endloop
endfacet
facet normal 1 0 0
outer loop
vertex -28.3 5.2 38.8
vertex -28.3 10.1 35.7
vertex -28.3 10.7 36.8
endloop
endfacet
facet normal 1 0 0
outer loop
vertex -28.3 5.2 38.8
vertex -28.3 10.7 36.8
vertex -28.3 5.9 39.8
endloop
endfacet
facet normal 0 0.85 -0.53
outer loop
vertex -28.3 10.1 35.7
vertex -34.1 10.1 35.7
vertex -34.1 10.7 36.8
endloop
endfacet
facet normal 0 0.85 -0.53
outer loop
vertex -28.3 10.1 35.7
vertex -34.1 10.7 36.8
vertex -28.3 10.7 36.8
endloop
endfacet
facet normal -1 0 0
outer loop
vertex -34.1 10.1 35.7
vertex -34.1 5.2 38.8
vertex -34.1 5.9 39.8
endloop
endfacet
facet normal -1 0 0
outer loop
vertex -34.1 10.1 35.7
vertex -34.1 5.9 39.8
vertex -34.1 10.7 36.8
endloop
endfacet
facet normal 0 -0.53 -0.85
outer loop
vertex -24 8.8 36.6
vertex 24 8.8 36.6
vertex 24 6.5 38
endloop
endfacet
facet normal 0 -0.53 -0.85
outer loop
vertex -24 8.8 36.6
vertex 24 6.5 38
vertex -24 6.5 38
endloop
endfacet
facet normal 0 0.53 0.85
outer loop
vertex -24 7 38.8
vertex 24 7 38.8
vertex 24 9.3 37.4
endloop
endfacet
facet normal 0 0.53 0.85
outer loop
vertex -24 7 38.8
vertex 24 9.3 37.4
vertex -24 9.3 37.4
endloop
endfacet
facet normal 0 -0.85 0.53
outer loop
vertex -24 6.5 38
vertex 24 6.5 38
vertex 24 7 38.8
endloop
endfacet
facet normal 0 -0.85 0.53
outer loop
vertex -24 6.5 38
vertex 24 7 38.8
vertex -24 7 38.8
endloop
endfacet
facet normal 1 0 0
outer loop
vertex 24 6.5 38
vertex 24 8.8 36.6
vertex 24 9.3 37.4
endloop
endfacet
facet normal 1 0 0
outer loop
vertex 24 6.5 38
vertex 24 9.3 37.4
vertex 24 7 38.8
endloop
endfacet
facet normal 0 0.85 -0.53
outer loop
vertex 24 8.8 36.6
vertex -24 8.8 36.6
vertex -24 9.3 37.4
endloop
endfacet
facet normal 0 0.85 -0.53
outer loop
vertex 24 8.8 36.6
vertex -24 9.3 37.4
vertex 24 9.3 37.4
endloop
endfacet
facet normal -1 0 0
outer loop
vertex -24 8.8 36.6
vertex -24 6.5 38
vertex -24 7 38.8
endloop
endfacet
facet normal -1 0 0
outer loop
vertex -24 8.8 36.6
vertex -24 7 38.8
vertex -24 9.3 37.4
endloop
endfacet
facet normal 0 -0.53 -0.85
outer loop
vertex -37.2 -24.2 57.2
vertex -6 -24.2 57.2
vertex -6 -26.4 58.6
endloop
endfacet
facet normal 0 -0.53 -0.85
outer loop
vertex -37.2 -24.2 57.2
vertex -6 -26.4 58.6
vertex -37.2 -26.4 58.6
endloop
endfacet
facet normal 0 0.53 0.85
outer loop
vertex -37.2 -25.9 59.4
vertex -6 -25.9 59.4
vertex -6 -23.7 58
endloop
endfacet
facet normal 0 0.53 0.85
outer loop
vertex -37.2 -25.9 59.4
vertex -6 -23.7 58
vertex -37.2 -23.7 58
endloop
endfacet
facet normal 0 -0.85 0.53
outer loop
vertex -37.2 -26.4 58.6
vertex -6 -26.4 58.6
vertex -6 -25.9 59.4
endloop
endfacet
facet normal 0 -0.85 0.53
outer loop
vertex -37.2 -26.4 58.6
vertex -6 -25.9 59.4
vertex -37.2 -25.9 59.4
endloop
endfacet
facet normal 1 0 0
outer loop
vertex -6 -26.4 58.6
vertex -6 -24.2 57.2
vertex -6 -23.7 58
endloop
endfacet
facet normal 1 0 0
outer loop
vertex -6 -26.4 58.6
vertex -6 -23.7 58
vertex -6 -25.9 59.4
endloop
endfacet
facet normal 0 0.85 -0.53
outer loop
vertex -6 -24.2 57.2
vertex -37.2 -24.2 57.2
vertex -37.2 -23.7 58
endloop
endfacet
facet normal 0 0.85 -0.53
outer loop
vertex -6 -24.2 57.2
vertex -37.2 -23.7 58
vertex -6 -23.7 58
endloop
endfacet
facet normal -1 0 0
outer loop
vertex -37.2 -24.2 57.2
vertex -37.2 -26.4 58.6
vertex -37.2 -25.9 59.4
endloop
endfacet
facet normal -1 0 0
outer loop
vertex -37.2 -24.2 57.2
vertex -37.2 -25.9 59.4
vertex -37.2 -23.7 58
endloop
endfacet
facet normal 0 -0.53 -0.85
outer loop
vertex -36 -32.3 62.3
vertex -12 -32.3 62.3
vertex -12 -34.6 63.7
endloop
endfacet
facet normal 0 -0.53 -0.85
outer loop
vertex -36 -32.3 62.3
vertex -12 -34.6 63.7
vertex -36 -34.6 63.7
endloop
endfacet
facet normal 0 0.53 0.85
outer loop
vertex -36 -34.1 64.5
vertex -12 -34.1 64.5
vertex -12 -31.8 63.1
endloop
endfacet
facet normal 0 0.53 0.85
outer loop
vertex -36 -34.1 64.5
vertex -12 -31.8 63.1
vertex -36 -31.8 63.1
endloop
endfacet
facet normal 0 -0.85 0.53
outer loop
vertex -36 -34.6 63.7
vertex -12 -34.6 63.7
vertex -12 -34.1 64.5
endloop
endfacet
facet normal 0 -0.85 0.53
outer loop
vertex -36 -34.6 63.7
vertex -12 -34.1 64.5
vertex -36 -34.1 64.5
endloop
endfacet
facet normal 1 0 0
outer loop
vertex -12 -34.6 63.7
vertex -12 -32.3 62.3
vertex -12 -31.8 63.1
endloop
endfacet
facet normal 1 0 0
outer loop
vertex -12 -34.6 63.7
vertex -12 -31.8 63.1
vertex -12 -34.1 64.5
endloop
endfacet
facet normal 0 0.85 -0.53
outer loop
vertex -12 -32.3 62.3
vertex -36 -32.3 62.3
vertex -36 -31.8 63.1
endloop
endfacet
facet normal 0 0.85 -0.53
outer loop
vertex -12 -32.3 62.3
vertex -36 -31.8 63.1
vertex -12 -31.8 63.1
endloop
endfacet
facet normal -1 0 0
outer loop
vertex -36 -32.3 62.3
vertex -36 -34.6 63.7
vertex -36 -34.1 64.5
endloop
endfacet
facet normal -1 0 0
outer loop
vertex -36 -32.3 62.3
vertex -36 -34.1 64.5
vertex -36 -31.8 63.1
endloop
endfacet
facet normal 0 -0.53 -0.85
outer loop
vertex -7.5 -8.6 47.4
vertex 37.5 -2.6 43.7
vertex 41.1 -21.7 55.6
endloop
endfacet
facet normal 0 -0.53 -0.85
outer loop
vertex -7.5 -8.6 47.4
vertex 41.1 -21.7 55.6
vertex -3.9 -27.7 59.4
endloop
endfacet
facet normal 0 0.53 0.85
outer loop
vertex -3.9 -25.9 62.2
vertex 41.1 -19.9 58.4
vertex 37.5 -0.8 46.5
endloop
endfacet
facet normal 0 0.53 0.85
outer loop
vertex -3.9 -25.9 62.2
vertex 37.5 -0.8 46.5
vertex -7.5 -6.8 50.3
endloop
endfacet
facet normal 0.16 -0.84 0.52
outer loop
vertex -3.9 -27.7 59.4
vertex 41.1 -21.7 55.6
vertex 41.1 -19.9 58.4
endloop
endfacet
facet normal 0.16 -0.84 0.52
outer loop
vertex -3.9 -27.7 59.4
vertex 41.1 -19.9 58.4
vertex -3.9 -25.9 62.2
endloop
endfacet
facet normal 0.99 0.13 -0.08
outer loop
vertex 41.1 -21.7 55.6
vertex 37.5 -2.6 43.7
vertex 37.5 -0.8 46.5
endloop
endfacet
facet normal 0.99 0.13 -0.08
outer loop
vertex 41.1 -21.7 55.6
vertex 37.5 -0.8 46.5
vertex 41.1 -19.9 58.4
endloop
endfacet
facet normal -0.16 0.84 -0.52
outer loop
vertex 37.5 -2.6 43.7
vertex -7.5 -8.6 47.4
vertex -7.5 -6.8 50.3
endloop
endfacet
facet normal -0.16 0.84 -0.52
outer loop
vertex 37.5 -2.6 43.7
vertex -7.5 -6.8 50.3
vertex 37.5 -0.8 46.5
endloop
endfacet
facet normal -0.99 -0.13 0.08
outer loop
vertex -7.5 -8.6 47.4
vertex -3.9 -27.7 59.4
vertex -3.9 -25.9 62.2
endloop
endfacet
facet normal -0.99 -0.13 0.08
outer loop
vertex -7.5 -8.6 47.4
vertex -3.9 -25.9 62.2
vertex -7.5 -6.8 50.3
endloop
endfacet
facet normal 0 -0.53 -0.85
outer loop
vertex -8.9 -6 49.8
vertex 38.5 0.4 45.8
vertex 42.5 -20.7 59
endloop
endfacet
facet normal 0 -0.53 -0.85
outer loop
vertex -8.9 -6 49.8
vertex 42.5 -20.7 59
vertex -4.9 -27.1 62.9
endloop
endfacet
facet normal 0 0.53 0.85
outer loop
vertex -4.9 -25.3 65.8
vertex 42.5 -18.9 61.8
vertex 38.5 2.2 48.6
endloop
endfacet
facet normal 0 0.53 0.85
outer loop
vertex -4.9 -25.3 65.8
vertex 38.5 2.2 48.6
vertex -8.9 -4.2 52.6
endloop
endfacet
facet normal 0.16 -0.84 0.52
outer loop
vertex -4.9 -27.1 62.9
vertex 42.5 -20.7 59
vertex 42.5 -18.9 61.8
endloop
endfacet
facet normal 0.16 -0.84 0.52
outer loop
vertex -4.9 -27.1 62.9
vertex 42.5 -18.9 61.8
vertex -4.9 -25.3 65.8
endloop
endfacet
facet normal 0.99 0.13 -0.08
outer loop
vertex 42.5 -20.7 59
vertex 38.5 0.4 45.8
vertex 38.5 2.2 48.6
endloop
endfacet
facet normal 0.99 0.13 -0.08
outer loop
vertex 42.5 -20.7 59
vertex 38.5 2.2 48.6
vertex 42.5 -18.9 61.8
endloop
endfacet
facet normal -0.16 0.84 -0.52
outer loop
vertex 38.5 0.4 45.8
vertex -8.9 -6 49.8
vertex -8.9 -4.2 52.6
endloop
endfacet
facet normal -0.16 0.84 -0.52
outer loop
vertex 38.5 0.4 45.8
vertex -8.9 -4.2 52.6
vertex 38.5 2.2 48.6
endloop
endfacet
facet normal -0.99 -0.13 0.08
outer loop
vertex -8.9 -6 49.8
vertex -4.9 -27.1 62.9
vertex -4.9 -25.3 65.8
endloop
endfacet
facet normal -0.99 -0.13 0.08
outer loop
vertex -8.9 -6 49.8
vertex -4.9 -25.3 65.8
vertex -8.9 -4.2 52.6
endloop
endfacet
facet normal 0 -0.53 -0.85
outer loop
vertex -10.2 -3.4 52.1
vertex 39.5 3.3 47.9
vertex 43.8 -19.8 62.3
endloop
endfacet
facet normal 0 -0.53 -0.85
outer loop
vertex -10.2 -3.4 52.1
vertex 43.8 -19.8 62.3
vertex -5.9 -26.5 66.5
endloop
endfacet
facet normal 0 0.53 0.85
outer loop
vertex -5.9 -21.4 74.7
vertex 43.8 -14.7 70.5
vertex 39.5 8.4 56
endloop
endfacet
facet normal 0 0.53 0.85
outer loop
vertex -5.9 -21.4 74.7
vertex 39.5 8.4 56
vertex -10.2 1.7 60.2
endloop
endfacet
facet normal 0.16 -0.84 0.52
outer loop
vertex -5.9 -26.5 66.5
vertex 43.8 -19.8 62.3
vertex 43.8 -14.7 70.5
endloop
endfacet
facet normal 0.16 -0.84 0.52
outer loop
vertex -5.9 -26.5 66.5
vertex 43.8 -14.7 70.5
vertex -5.9 -21.4 74.7
endloop
endfacet
facet normal 0.99 0.13 -0.08
outer loop
vertex 43.8 -19.8 62.3
vertex 39.5 3.3 47.9
vertex 39.5 8.4 56
endloop
endfacet
facet normal 0.99 0.13 -0.08
outer loop
vertex 43.8 -19.8 62.3
vertex 39.5 8.4 56
vertex 43.8 -14.7 70.5
endloop
endfacet
facet normal -0.16 0.84 -0.52
outer loop
vertex 39.5 3.3 47.9
vertex -10.2 -3.4 52.1
vertex -10.2 1.7 60.2
endloop
endfacet
facet normal -0.16 0.84 -0.52
outer loop
vertex 39.5 3.3 47.9
vertex -10.2 1.7 60.2
vertex 39.5 8.4 56
endloop
endfacet
facet normal -0.99 -0.13 0.08
outer loop
vertex -10.2 -3.4 52.1
vertex -5.9 -26.5 66.5
vertex -5.9 -21.4 74.7
endloop
endfacet
facet normal -0.99 -0.13 0.08
outer loop
vertex -10.2 -3.4 52.1
vertex -5.9 -21.4 74.7
vertex -10.2 1.7 60.2
endloop
endfacet
facet normal 0.92 0.33 0.19
outer loop
vertex 28.8 -6.5 65.3
vertex 27.9 -2.6 62.9
vertex 27 -1.5 65.3
endloop
endfacet
facet normal 0.92 0.33 0.19
outer loop
vertex 28.8 -6.5 65.3
vertex 27 -1.5 65.3
vertex 27.8 -5.1 67.6
endloop
endfacet
facet normal 0.78 0.62 0.01
outer loop
vertex 27.9 -2.6 62.9
vertex 25.3 0.7 60.9
vertex 24.6 1.5 63.5
endloop
endfacet
facet normal 0.78 0.62 0.01
outer loop
vertex 27.9 -2.6 62.9
vertex 24.6 1.5 63.5
vertex 27 -1.5 65.3
endloop
endfacet
facet normal 0.52 0.84 -0.13
outer loop
vertex 25.3 0.7 60.9
vertex 21.4 2.9 59.5
vertex 21 3.6 62.2
endloop
endfacet
facet normal 0.52 0.84 -0.13
outer loop
vertex 25.3 0.7 60.9
vertex 21 3.6 62.2
vertex 24.6 1.5 63.5
endloop
endfacet
facet normal 0.18 0.96 -0.2
outer loop
vertex 21.4 2.9 59.5
vertex 16.8 3.7 59
vertex 16.8 4.3 61.7
endloop
endfacet
facet normal 0.18 0.96 -0.2
outer loop
vertex 21.4 2.9 59.5
vertex 16.8 4.3 61.7
vertex 21 3.6 62.2
endloop
endfacet
facet normal -0.18 0.96 -0.2
outer loop
vertex 16.8 3.7 59
vertex 12.2 2.9 59.5
vertex 12.6 3.6 62.2
endloop
endfacet
facet normal -0.18 0.96 -0.2
outer loop
vertex 16.8 3.7 59
vertex 12.6 3.6 62.2
vertex 16.8 4.3 61.7
endloop
endfacet
facet normal -0.52 0.84 -0.13
outer loop
vertex 12.2 2.9 59.5
vertex 8.3 0.7 60.9
vertex 9 1.5 63.5
endloop
endfacet
facet normal -0.52 0.84 -0.13
outer loop
vertex 12.2 2.9 59.5
vertex 9 1.5 63.5
vertex 12.6 3.6 62.2
endloop
endfacet
facet normal -0.78 0.62 0.01
outer loop
vertex 8.3 0.7 60.9
vertex 5.7 -2.6 62.9
vertex 6.6 -1.5 65.3
endloop
endfacet
facet normal -0.78 0.62 0.01
outer loop
vertex 8.3 0.7 60.9
vertex 6.6 -1.5 65.3
vertex 9 1.5 63.5
endloop
endfacet
facet normal -0.92 0.33 0.19
outer loop
vertex 5.7 -2.6 62.9
vertex 4.8 -6.5 65.3
vertex 5.8 -5.1 67.6
endloop
endfacet
facet normal -0.92 0.33 0.19
outer loop
vertex 5.7 -2.6 62.9
vertex 5.8 -5.1 67.6
vertex 6.6 -1.5 65.3
endloop
endfacet
facet normal -0.92 0.02 0.38
outer loop
vertex 4.8 -6.5 65.3
vertex 5.7 -10.4 67.8
vertex 6.6 -8.7 69.8
endloop
endfacet
facet normal -0.92 0.02 0.38
outer loop
vertex 4.8 -6.5 65.3
vertex 6.6 -8.7 69.8
vertex 5.8 -5.1 67.6
endloop
endfacet
facet normal -0.78 -0.27 0.56
outer loop
vertex 5.7 -10.4 67.8
vertex 8.3 -13.7 69.8
vertex 9 -11.7 71.7
endloop
endfacet
facet normal -0.78 -0.27 0.56
outer loop
vertex 5.7 -10.4 67.8
vertex 9 -11.7 71.7
vertex 6.6 -8.7 69.8
endloop
endfacet
facet normal -0.52 -0.49 0.7
outer loop
vertex 8.3 -13.7 69.8
vertex 12.2 -15.9 71.2
vertex 12.6 -13.7 73
endloop
endfacet
facet normal -0.52 -0.49 0.7
outer loop
vertex 8.3 -13.7 69.8
vertex 12.6 -13.7 73
vertex 9 -11.7 71.7
endloop
endfacet
facet normal -0.18 -0.61 0.77
outer loop
vertex 12.2 -15.9 71.2
vertex 16.8 -16.7 71.7
vertex 16.8 -14.5 73.4
endloop
endfacet
facet normal -0.18 -0.61 0.77
outer loop
vertex 12.2 -15.9 71.2
vertex 16.8 -14.5 73.4
vertex 12.6 -13.7 73
endloop
endfacet
facet normal 0.18 -0.61 0.77
outer loop
vertex 16.8 -16.7 71.7
vertex 21.4 -15.9 71.2
vertex 21 -13.7 73
endloop
endfacet
facet normal 0.18 -0.61 0.77
outer loop
vertex 16.8 -16.7 71.7
vertex 21 -13.7 73
vertex 16.8 -14.5 73.4
endloop
endfacet
facet normal 0.52 -0.49 0.7
outer loop
vertex 21.4 -15.9 71.2
vertex 25.3 -13.7 69.8
vertex 24.6 -11.7 71.7
endloop
endfacet
facet normal 0.52 -0.49 0.7
outer loop
vertex 21.4 -15.9 71.2
vertex 24.6 -11.7 71.7
vertex 21 -13.7 73
endloop
endfacet
facet normal 0.78 -0.27 0.56
outer loop
vertex 25.3 -13.7 69.8
vertex 27.9 -10.4 67.8
vertex 27 -8.7 69.8
endloop
endfacet
facet normal 0.78 -0.27 0.56
outer loop
vertex 25.3 -13.7 69.8
vertex 27 -8.7 69.8
vertex 24.6 -11.7 71.7
endloop
endfacet
facet normal 0.92 0.02 0.38
outer loop
vertex 27.9 -10.4 67.8
vertex 28.8 -6.5 65.3
vertex 27.8 -5.1 67.6
endloop
endfacet
facet normal 0.92 0.02 0.38
outer loop
vertex 27.9 -10.4 67.8
vertex 27.8 -5.1 67.6
vertex 27 -8.7 69.8
endloop
endfacet
facet normal 0.75 0.47 0.47
outer loop
vertex 27.8 -5.1 67.6
vertex 27 -1.5 65.3
vertex 22.8 -0.2 70.8
endloop
endfacet
facet normal 0.75 0.47 0.47
outer loop
vertex 27.8 -5.1 67.6
vertex 22.8 -0.2 70.8
vertex 23.3 -2.3 72.1
endloop
endfacet
facet normal 0.63 0.7 0.32
outer loop
vertex 27 -1.5 65.3
vertex 24.6 1.5 63.5
vertex 21.4 1.6 69.6
endloop
endfacet
facet normal 0.63 0.7 0.32
outer loop
vertex 27 -1.5 65.3
vertex 21.4 1.6 69.6
vertex 22.8 -0.2 70.8
endloop
endfacet
facet normal 0.42 0.88 0.21
outer loop
vertex 24.6 1.5 63.5
vertex 21 3.6 62.2
vertex 19.3 2.8 68.9
endloop
endfacet
facet normal 0.42 0.88 0.21
outer loop
vertex 24.6 1.5 63.5
vertex 19.3 2.8 68.9
vertex 21.4 1.6 69.6
endloop
endfacet
facet normal 0.15 0.98 0.15
outer loop
vertex 21 3.6 62.2
vertex 16.8 4.3 61.7
vertex 16.8 3.2 68.6
endloop
endfacet
facet normal 0.15 0.98 0.15
outer loop
vertex 21 3.6 62.2
vertex 16.8 3.2 68.6
vertex 19.3 2.8 68.9
endloop
endfacet
facet normal -0.15 0.98 0.15
outer loop
vertex 16.8 4.3 61.7
vertex 12.6 3.6 62.2
vertex 14.3 2.8 68.9
endloop
endfacet
facet normal -0.15 0.98 0.15
outer loop
vertex 16.8 4.3 61.7
vertex 14.3 2.8 68.9
vertex 16.8 3.2 68.6
endloop
endfacet
facet normal -0.42 0.88 0.21
outer loop
vertex 12.6 3.6 62.2
vertex 9 1.5 63.5
vertex 12.2 1.6 69.6
endloop
endfacet
facet normal -0.42 0.88 0.21
outer loop
vertex 12.6 3.6 62.2
vertex 12.2 1.6 69.6
vertex 14.3 2.8 68.9
endloop
endfacet
facet normal -0.63 0.7 0.32
outer loop
vertex 9 1.5 63.5
vertex 6.6 -1.5 65.3
vertex 10.8 -0.2 70.8
endloop
endfacet
facet normal -0.63 0.7 0.32
outer loop
vertex 9 1.5 63.5
vertex 10.8 -0.2 70.8
vertex 12.2 1.6 69.6
endloop
endfacet
facet normal -0.75 0.47 0.47
outer loop
vertex 6.6 -1.5 65.3
vertex 5.8 -5.1 67.6
vertex 10.3 -2.3 72.1
endloop
endfacet
facet normal -0.75 0.47 0.47
outer loop
vertex 6.6 -1.5 65.3
vertex 10.3 -2.3 72.1
vertex 10.8 -0.2 70.8
endloop
endfacet
facet normal -0.75 0.22 0.63
outer loop
vertex 5.8 -5.1 67.6
vertex 6.6 -8.7 69.8
vertex 10.8 -4.4 73.4
endloop
endfacet
facet normal -0.75 0.22 0.63
outer loop
vertex 5.8 -5.1 67.6
vertex 10.8 -4.4 73.4
vertex 10.3 -2.3 72.1
endloop
endfacet
facet normal -0.63 -0.02 0.77
outer loop
vertex 6.6 -8.7 69.8
vertex 9 -11.7 71.7
vertex 12.2 -6.2 74.5
endloop
endfacet
facet normal -0.63 -0.02 0.77
outer loop
vertex 6.6 -8.7 69.8
vertex 12.2 -6.2 74.5
vertex 10.8 -4.4 73.4
endloop
endfacet
facet normal -0.42 -0.2 0.88
outer loop
vertex 9 -11.7 71.7
vertex 12.6 -13.7 73
vertex 14.3 -7.4 75.2
endloop
endfacet
facet normal -0.42 -0.2 0.88
outer loop
vertex 9 -11.7 71.7
vertex 14.3 -7.4 75.2
vertex 12.2 -6.2 74.5
endloop
endfacet
facet normal -0.15 -0.29 0.94
outer loop
vertex 12.6 -13.7 73
vertex 16.8 -14.5 73.4
vertex 16.8 -7.8 75.5
endloop
endfacet
facet normal -0.15 -0.29 0.94
outer loop
vertex 12.6 -13.7 73
vertex 16.8 -7.8 75.5
vertex 14.3 -7.4 75.2
endloop
endfacet
facet normal 0.15 -0.29 0.94
outer loop
vertex 16.8 -14.5 73.4
vertex 21 -13.7 73
vertex 19.3 -7.4 75.2
endloop
endfacet
facet normal 0.15 -0.29 0.94
outer loop
vertex 16.8 -14.5 73.4
vertex 19.3 -7.4 75.2
vertex 16.8 -7.8 75.5
endloop
endfacet
facet normal 0.42 -0.2 0.88
outer loop
vertex 21 -13.7 73
vertex 24.6 -11.7 71.7
vertex 21.4 -6.2 74.5
endloop
endfacet
facet normal 0.42 -0.2 0.88
outer loop
vertex 21 -13.7 73
vertex 21.4 -6.2 74.5
vertex 19.3 -7.4 75.2
endloop
endfacet
facet normal 0.63 -0.02 0.77
outer loop
vertex 24.6 -11.7 71.7
vertex 27 -8.7 69.8
vertex 22.8 -4.4 73.4
endloop
endfacet
facet normal 0.63 -0.02 0.77
outer loop
vertex 24.6 -11.7 71.7
vertex 22.8 -4.4 73.4
vertex 21.4 -6.2 74.5
endloop
endfacet
facet normal 0.75 0.22 0.63
outer loop
vertex 27 -8.7 69.8
vertex 27.8 -5.1 67.6
vertex 23.3 -2.3 72.1
endloop
endfacet
facet normal 0.75 0.22 0.63
outer loop
vertex 27 -8.7 69.8
vertex 23.3 -2.3 72.1
vertex 22.8 -4.4 73.4
endloop
endfacet
facet normal 0.95 0.28 0.09
outer loop
vertex 23.3 -2.3 72.1
vertex 22.8 -0.2 70.8
vertex 21.2 3 77
endloop
endfacet
facet normal 0.95 0.28 0.09
outer loop
vertex 23.3 -2.3 72.1
vertex 21.2 3 77
vertex 21.6 1.4 78
endloop
endfacet
facet normal 0.81 0.58 -0.09
outer loop
vertex 22.8 -0.2 70.8
vertex 21.4 1.6 69.6
vertex 20.2 4.3 76.2
endloop
endfacet
facet normal 0.81 0.58 -0.09
outer loop
vertex 22.8 -0.2 70.8
vertex 20.2 4.3 76.2
vertex 21.2 3 77
endloop
endfacet
facet normal 0.54 0.81 -0.23
outer loop
vertex 21.4 1.6 69.6
vertex 19.3 2.8 68.9
vertex 18.6 5.2 75.6
endloop
endfacet
facet normal 0.54 0.81 -0.23
outer loop
vertex 21.4 1.6 69.6
vertex 18.6 5.2 75.6
vertex 20.2 4.3 76.2
endloop
endfacet
facet normal 0.19 0.93 -0.31
outer loop
vertex 19.3 2.8 68.9
vertex 16.8 3.2 68.6
vertex 16.8 5.5 75.4
endloop
endfacet
facet normal 0.19 0.93 -0.31
outer loop
vertex 19.3 2.8 68.9
vertex 16.8 5.5 75.4
vertex 18.6 5.2 75.6
endloop
endfacet
facet normal -0.19 0.93 -0.31
outer loop
vertex 16.8 3.2 68.6
vertex 14.3 2.8 68.9
vertex 15 5.2 75.6
endloop
endfacet
facet normal -0.19 0.93 -0.31
outer loop
vertex 16.8 3.2 68.6
vertex 15 5.2 75.6
vertex 16.8 5.5 75.4
endloop
endfacet
facet normal -0.54 0.81 -0.23
outer loop
vertex 14.3 2.8 68.9
vertex 12.2 1.6 69.6
vertex 13.4 4.3 76.2
endloop
endfacet
facet normal -0.54 0.81 -0.23
outer loop
vertex 14.3 2.8 68.9
vertex 13.4 4.3 76.2
vertex 15 5.2 75.6
endloop
endfacet
facet normal -0.81 0.58 -0.09
outer loop
vertex 12.2 1.6 69.6
vertex 10.8 -0.2 70.8
vertex 12.4 3 77
endloop
endfacet
facet normal -0.81 0.58 -0.09
outer loop
vertex 12.2 1.6 69.6
vertex 12.4 3 77
vertex 13.4 4.3 76.2
endloop
endfacet
facet normal -0.95 0.28 0.09
outer loop
vertex 10.8 -0.2 70.8
vertex 10.3 -2.3 72.1
vertex 12 1.4 78
endloop
endfacet
facet normal -0.95 0.28 0.09
outer loop
vertex 10.8 -0.2 70.8
vertex 12 1.4 78
vertex 12.4 3 77
endloop
endfacet
facet normal -0.95 -0.04 0.3
outer loop
vertex 10.3 -2.3 72.1
vertex 10.8 -4.4 73.4
vertex 12.4 -0.2 78.9
endloop
endfacet
facet normal -0.95 -0.04 0.3
outer loop
vertex 10.3 -2.3 72.1
vertex 12.4 -0.2 78.9
vertex 12 1.4 78
endloop
endfacet
facet normal -0.81 -0.34 0.48
outer loop
vertex 10.8 -4.4 73.4
vertex 12.2 -6.2 74.5
vertex 13.4 -1.5 79.8
endloop
endfacet
facet normal -0.81 -0.34 0.48
outer loop
vertex 10.8 -4.4 73.4
vertex 13.4 -1.5 79.8
vertex 12.4 -0.2 78.9
endloop
endfacet
facet normal -0.54 -0.56 0.62
outer loop
vertex 12.2 -6.2 74.5
vertex 14.3 -7.4 75.2
vertex 15 -2.4 80.3
endloop
endfacet
facet normal -0.54 -0.56 0.62
outer loop
vertex 12.2 -6.2 74.5
vertex 15 -2.4 80.3
vertex 13.4 -1.5 79.8
endloop
endfacet
facet normal -0.19 -0.69 0.7
outer loop
vertex 14.3 -7.4 75.2
vertex 16.8 -7.8 75.5
vertex 16.8 -2.7 80.5
endloop
endfacet
facet normal -0.19 -0.69 0.7
outer loop
vertex 14.3 -7.4 75.2
vertex 16.8 -2.7 80.5
vertex 15 -2.4 80.3
endloop
endfacet
facet normal 0.19 -0.69 0.7
outer loop
vertex 16.8 -7.8 75.5
vertex 19.3 -7.4 75.2
vertex 18.6 -2.4 80.3
endloop
endfacet
facet normal 0.19 -0.69 0.7
outer loop
vertex 16.8 -7.8 75.5
vertex 18.6 -2.4 80.3
vertex 16.8 -2.7 80.5
endloop
endfacet
facet normal 0.54 -0.56 0.62
outer loop
vertex 19.3 -7.4 75.2
vertex 21.4 -6.2 74.5
vertex 20.2 -1.5 79.8
endloop
endfacet
facet normal 0.54 -0.56 0.62
outer loop
vertex 19.3 -7.4 75.2
vertex 20.2 -1.5 79.8
vertex 18.6 -2.4 80.3
endloop
endfacet
facet normal 0.81 -0.34 0.48
outer loop
vertex 21.4 -6.2 74.5
vertex 22.8 -4.4 73.4
vertex 21.2 -0.2 78.9
endloop
endfacet
facet normal 0.81 -0.34 0.48
outer loop
vertex 21.4 -6.2 74.5
vertex 21.2 -0.2 78.9
vertex 20.2 -1.5 79.8
endloop
endfacet
facet normal 0.95 -0.04 0.3
outer loop
vertex 22.8 -4.4 73.4
vertex 23.3 -2.3 72.1
vertex 21.6 1.4 78
endloop
endfacet
facet normal 0.95 -0.04 0.3
outer loop
vertex 22.8 -4.4 73.4
vertex 21.6 1.4 78
vertex 21.2 -0.2 78.9
endloop
endfacet
facet normal 0.98 0.12 -0.17
outer loop
vertex 21.6 1.4 78
vertex 21.2 3 77
vertex 21.7 6.3 82
endloop
endfacet
facet normal 0.98 0.12 -0.17
outer loop
vertex 21.6 1.4 78
vertex 21.7 6.3 82
vertex 22.1 4.6 83.1
endloop
endfacet
facet normal 0.83 0.43 -0.36
outer loop
vertex 21.2 3 77
vertex 20.2 4.3 76.2
vertex 20.5 7.7 81.1
endloop
endfacet
facet normal 0.83 0.43 -0.36
outer loop
vertex 21.2 3 77
vertex 20.5 7.7 81.1
vertex 21.7 6.3 82
endloop
endfacet
facet normal 0.55 0.66 -0.51
outer loop
vertex 20.2 4.3 76.2
vertex 18.6 5.2 75.6
vertex 18.8 8.7 80.5
endloop
endfacet
facet normal 0.55 0.66 -0.51
outer loop
vertex 20.2 4.3 76.2
vertex 18.8 8.7 80.5
vertex 20.5 7.7 81.1
endloop
endfacet
facet normal 0.19 0.79 -0.58
outer loop
vertex 18.6 5.2 75.6
vertex 16.8 5.5 75.4
vertex 16.8 9.1 80.3
endloop
endfacet
facet normal 0.19 0.79 -0.58
outer loop
vertex 18.6 5.2 75.6
vertex 16.8 9.1 80.3
vertex 18.8 8.7 80.5
endloop
endfacet
facet normal -0.19 0.79 -0.58
outer loop
vertex 16.8 5.5 75.4
vertex 15 5.2 75.6
vertex 14.8 8.7 80.5
endloop
endfacet
facet normal -0.19 0.79 -0.58
outer loop
vertex 16.8 5.5 75.4
vertex 14.8 8.7 80.5
vertex 16.8 9.1 80.3
endloop
endfacet
facet normal -0.55 0.66 -0.51
outer loop
vertex 15 5.2 75.6
vertex 13.4 4.3 76.2
vertex 13.1 7.7 81.1
endloop
endfacet
facet normal -0.55 0.66 -0.51
outer loop
vertex 15 5.2 75.6
vertex 13.1 7.7 81.1
vertex 14.8 8.7 80.5
endloop
endfacet
facet normal -0.83 0.43 -0.36
outer loop
vertex 13.4 4.3 76.2
vertex 12.4 3 77
vertex 11.9 6.3 82
endloop
endfacet
facet normal -0.83 0.43 -0.36
outer loop
vertex 13.4 4.3 76.2
vertex 11.9 6.3 82
vertex 13.1 7.7 81.1
endloop
endfacet
facet normal -0.98 0.12 -0.17
outer loop
vertex 12.4 3 77
vertex 12 1.4 78
vertex 11.5 4.6 83.1
endloop
endfacet
facet normal -0.98 0.12 -0.17
outer loop
vertex 12.4 3 77
vertex 11.5 4.6 83.1
vertex 11.9 6.3 82
endloop
endfacet
facet normal -0.98 -0.21 0.04
outer loop
vertex 12 1.4 78
vertex 12.4 -0.2 78.9
vertex 11.9 2.9 84.1
endloop
endfacet
facet normal -0.98 -0.21 0.04
outer loop
vertex 12 1.4 78
vertex 11.9 2.9 84.1
vertex 11.5 4.6 83.1
endloop
endfacet
facet normal -0.83 -0.51 0.23
outer loop
vertex 12.4 -0.2 78.9
vertex 13.4 -1.5 79.8
vertex 13.1 1.4 85
endloop
endfacet
facet normal -0.83 -0.51 0.23
outer loop
vertex 12.4 -0.2 78.9
vertex 13.1 1.4 85
vertex 11.9 2.9 84.1
endloop
endfacet
facet normal -0.55 -0.74 0.37
outer loop
vertex 13.4 -1.5 79.8
vertex 15 -2.4 80.3
vertex 14.8 0.4 85.6
endloop
endfacet
facet normal -0.55 -0.74 0.37
outer loop
vertex 13.4 -1.5 79.8
vertex 14.8 0.4 85.6
vertex 13.1 1.4 85
endloop
endfacet
facet normal -0.19 -0.87 0.45
outer loop
vertex 15 -2.4 80.3
vertex 16.8 -2.7 80.5
vertex 16.8 0.1 85.9
endloop
endfacet
facet normal -0.19 -0.87 0.45
outer loop
vertex 15 -2.4 80.3
vertex 16.8 0.1 85.9
vertex 14.8 0.4 85.6
endloop
endfacet
facet normal 0.19 -0.87 0.45
outer loop
vertex 16.8 -2.7 80.5
vertex 18.6 -2.4 80.3
vertex 18.8 0.4 85.6
endloop
endfacet
facet normal 0.19 -0.87 0.45
outer loop
vertex 16.8 -2.7 80.5
vertex 18.8 0.4 85.6
vertex 16.8 0.1 85.9
endloop
endfacet
facet normal 0.55 -0.74 0.37
outer loop
vertex 18.6 -2.4 80.3
vertex 20.2 -1.5 79.8
vertex 20.5 1.4 85
endloop
endfacet
facet normal 0.55 -0.74 0.37
outer loop
vertex 18.6 -2.4 80.3
vertex 20.5 1.4 85
vertex 18.8 0.4 85.6
endloop
endfacet
facet normal 0.83 -0.51 0.23
outer loop
vertex 20.2 -1.5 79.8
vertex 21.2 -0.2 78.9
vertex 21.7 2.9 84.1
endloop
endfacet
facet normal 0.83 -0.51 0.23
outer loop
vertex 20.2 -1.5 79.8
vertex 21.7 2.9 84.1
vertex 20.5 1.4 85
endloop
endfacet
facet normal 0.98 -0.21 0.04
outer loop
vertex 21.2 -0.2 78.9
vertex 21.6 1.4 78
vertex 22.1 4.6 83.1
endloop
endfacet
facet normal 0.98 -0.21 0.04
outer loop
vertex 21.2 -0.2 78.9
vertex 22.1 4.6 83.1
vertex 21.7 2.9 84.1
endloop
endfacet
facet normal 0.89 -0.07 -0.45
outer loop
vertex 22.1 4.6 83.1
vertex 21.7 6.3 82
vertex 24.8 11.2 87.4
endloop
endfacet
facet normal 0.89 -0.07 -0.45
outer loop
vertex 22.1 4.6 83.1
vertex 24.8 11.2 87.4
vertex 25.4 8.4 89.2
endloop
endfacet
facet normal 0.76 0.21 -0.62
outer loop
vertex 21.7 6.3 82
vertex 20.5 7.7 81.1
vertex 22.9 13.6 85.9
endloop
endfacet
facet normal 0.76 0.21 -0.62
outer loop
vertex 21.7 6.3 82
vertex 22.9 13.6 85.9
vertex 24.8 11.2 87.4
endloop
endfacet
facet normal 0.51 0.42 -0.75
outer loop
vertex 20.5 7.7 81.1
vertex 18.8 8.7 80.5
vertex 20.1 15.2 84.9
endloop
endfacet
facet normal 0.51 0.42 -0.75
outer loop
vertex 20.5 7.7 81.1
vertex 20.1 15.2 84.9
vertex 22.9 13.6 85.9
endloop
endfacet
facet normal 0.18 0.54 -0.83
outer loop
vertex 18.8 8.7 80.5
vertex 16.8 9.1 80.3
vertex 16.8 15.7 84.6
endloop
endfacet
facet normal 0.18 0.54 -0.83
outer loop
vertex 18.8 8.7 80.5
vertex 16.8 15.7 84.6
vertex 20.1 15.2 84.9
endloop
endfacet
facet normal -0.18 0.54 -0.83
outer loop
vertex 16.8 9.1 80.3
vertex 14.8 8.7 80.5
vertex 13.5 15.2 84.9
endloop
endfacet
facet normal -0.18 0.54 -0.83
outer loop
vertex 16.8 9.1 80.3
vertex 13.5 15.2 84.9
vertex 16.8 15.7 84.6
endloop
endfacet
facet normal -0.51 0.42 -0.75
outer loop
vertex 14.8 8.7 80.5
vertex 13.1 7.7 81.1
vertex 10.7 13.6 85.9
endloop
endfacet
facet normal -0.51 0.42 -0.75
outer loop
vertex 14.8 8.7 80.5
vertex 10.7 13.6 85.9
vertex 13.5 15.2 84.9
endloop
endfacet
facet normal -0.76 0.21 -0.62
outer loop
vertex 13.1 7.7 81.1
vertex 11.9 6.3 82
vertex 8.8 11.2 87.4
endloop
endfacet
facet normal -0.76 0.21 -0.62
outer loop
vertex 13.1 7.7 81.1
vertex 8.8 11.2 87.4
vertex 10.7 13.6 85.9
endloop
endfacet
facet normal -0.89 -0.07 -0.45
outer loop
vertex 11.9 6.3 82
vertex 11.5 4.6 83.1
vertex 8.2 8.4 89.2
endloop
endfacet
facet normal -0.89 -0.07 -0.45
outer loop
vertex 11.9 6.3 82
vertex 8.2 8.4 89.2
vertex 8.8 11.2 87.4
endloop
endfacet
facet normal -0.89 -0.37 -0.26
outer loop
vertex 11.5 4.6 83.1
vertex 11.9 2.9 84.1
vertex 8.8 5.6 90.9
endloop
endfacet
facet normal -0.89 -0.37 -0.26
outer loop
vertex 11.5 4.6 83.1
vertex 8.8 5.6 90.9
vertex 8.2 8.4 89.2
endloop
endfacet
facet normal -0.76 -0.65 -0.09
outer loop
vertex 11.9 2.9 84.1
vertex 13.1 1.4 85
vertex 10.7 3.2 92.4
endloop
endfacet
facet normal -0.76 -0.65 -0.09
outer loop
vertex 11.9 2.9 84.1
vertex 10.7 3.2 92.4
vertex 8.8 5.6 90.9
endloop
endfacet
facet normal -0.51 -0.86 0.05
outer loop
vertex 13.1 1.4 85
vertex 14.8 0.4 85.6
vertex 13.5 1.6 93.4
endloop
endfacet
facet normal -0.51 -0.86 0.05
outer loop
vertex 13.1 1.4 85
vertex 13.5 1.6 93.4
vertex 10.7 3.2 92.4
endloop
endfacet
facet normal -0.18 -0.98 0.12
outer loop
vertex 14.8 0.4 85.6
vertex 16.8 0.1 85.9
vertex 16.8 1.1 93.7
endloop
endfacet
facet normal -0.18 -0.98 0.12
outer loop
vertex 14.8 0.4 85.6
vertex 16.8 1.1 93.7
vertex 13.5 1.6 93.4
endloop
endfacet
facet normal 0.18 -0.98 0.12
outer loop
vertex 16.8 0.1 85.9
vertex 18.8 0.4 85.6
vertex 20.1 1.6 93.4
endloop
endfacet
facet normal 0.18 -0.98 0.12
outer loop
vertex 16.8 0.1 85.9
vertex 20.1 1.6 93.4
vertex 16.8 1.1 93.7
endloop
endfacet
facet normal 0.51 -0.86 0.05
outer loop
vertex 18.8 0.4 85.6
vertex 20.5 1.4 85
vertex 22.9 3.2 92.4
endloop
endfacet
facet normal 0.51 -0.86 0.05
outer loop
vertex 18.8 0.4 85.6
vertex 22.9 3.2 92.4
vertex 20.1 1.6 93.4
endloop
endfacet
facet normal 0.76 -0.65 -0.09
outer loop
vertex 20.5 1.4 85
vertex 21.7 2.9 84.1
vertex 24.8 5.6 90.9
endloop
endfacet
facet normal 0.76 -0.65 -0.09
outer loop
vertex 20.5 1.4 85
vertex 24.8 5.6 90.9
vertex 22.9 3.2 92.4
endloop
endfacet
facet normal 0.89 -0.37 -0.26
outer loop
vertex 21.7 2.9 84.1
vertex 22.1 4.6 83.1
vertex 25.4 8.4 89.2
endloop
endfacet
facet normal 0.89 -0.37 -0.26
outer loop
vertex 21.7 2.9 84.1
vertex 25.4 8.4 89.2
vertex 24.8 5.6 90.9
endloop
endfacet
facet normal 0.92 -0.02 -0.38
outer loop
vertex 25.4 8.4 89.2
vertex 24.8 11.2 87.4
vertex 27.2 15.9 93
endloop
endfacet
facet normal 0.92 -0.02 -0.38
outer loop
vertex 25.4 8.4 89.2
vertex 27.2 15.9 93
vertex 28.1 12.2 95.3
endloop
endfacet
facet normal 0.78 0.26 -0.56
outer loop
vertex 24.8 11.2 87.4
vertex 22.9 13.6 85.9
vertex 24.8 19 91
endloop
endfacet
facet normal 0.78 0.26 -0.56
outer loop
vertex 24.8 11.2 87.4
vertex 24.8 19 91
vertex 27.2 15.9 93
endloop
endfacet
facet normal 0.52 0.48 -0.7
outer loop
vertex 22.9 13.6 85.9
vertex 20.1 15.2 84.9
vertex 21.1 21 89.7
endloop
endfacet
facet normal 0.52 0.48 -0.7
outer loop
vertex 22.9 13.6 85.9
vertex 21.1 21 89.7
vertex 24.8 19 91
endloop
endfacet
facet normal 0.18 0.6 -0.78
outer loop
vertex 20.1 15.2 84.9
vertex 16.8 15.7 84.6
vertex 16.8 21.8 89.3
endloop
endfacet
facet normal 0.18 0.6 -0.78
outer loop
vertex 20.1 15.2 84.9
vertex 16.8 21.8 89.3
vertex 21.1 21 89.7
endloop
endfacet
facet normal -0.18 0.6 -0.78
outer loop
vertex 16.8 15.7 84.6
vertex 13.5 15.2 84.9
vertex 12.5 21 89.7
endloop
endfacet
facet normal -0.18 0.6 -0.78
outer loop
vertex 16.8 15.7 84.6
vertex 12.5 21 89.7
vertex 16.8 21.8 89.3
endloop
endfacet
facet normal -0.52 0.48 -0.7
outer loop
vertex 13.5 15.2 84.9
vertex 10.7 13.6 85.9
vertex 8.8 19 91
endloop
endfacet
facet normal -0.52 0.48 -0.7
outer loop
vertex 13.5 15.2 84.9
vertex 8.8 19 91
vertex 12.5 21 89.7
endloop
endfacet
facet normal -0.78 0.26 -0.56
outer loop
vertex 10.7 13.6 85.9
vertex 8.8 11.2 87.4
vertex 6.4 15.9 93
endloop
endfacet
facet normal -0.78 0.26 -0.56
outer loop
vertex 10.7 13.6 85.9
vertex 6.4 15.9 93
vertex 8.8 19 91
endloop
endfacet
facet normal -0.92 -0.02 -0.38
outer loop
vertex 8.8 11.2 87.4
vertex 8.2 8.4 89.2
vertex 5.5 12.2 95.3
endloop
endfacet
facet normal -0.92 -0.02 -0.38
outer loop
vertex 8.8 11.2 87.4
vertex 5.5 12.2 95.3
vertex 6.4 15.9 93
endloop
endfacet
facet normal -0.92 -0.34 -0.19
outer loop
vertex 8.2 8.4 89.2
vertex 8.8 5.6 90.9
vertex 6.4 8.5 97.6
endloop
endfacet
facet normal -0.92 -0.34 -0.19
outer loop
vertex 8.2 8.4 89.2
vertex 6.4 8.5 97.6
vertex 5.5 12.2 95.3
endloop
endfacet
facet normal -0.78 -0.62 -0.01
outer loop
vertex 8.8 5.6 90.9
vertex 10.7 3.2 92.4
vertex 8.8 5.4 99.5
endloop
endfacet
facet normal -0.78 -0.62 -0.01
outer loop
vertex 8.8 5.6 90.9
vertex 8.8 5.4 99.5
vertex 6.4 8.5 97.6
endloop
endfacet
facet normal -0.52 -0.84 0.13
outer loop
vertex 10.7 3.2 92.4
vertex 13.5 1.6 93.4
vertex 12.5 3.4 100.8
endloop
endfacet
facet normal -0.52 -0.84 0.13
outer loop
vertex 10.7 3.2 92.4
vertex 12.5 3.4 100.8
vertex 8.8 5.4 99.5
endloop
endfacet
facet normal -0.18 -0.96 0.2
outer loop
vertex 13.5 1.6 93.4
vertex 16.8 1.1 93.7
vertex 16.8 2.6 101.2
endloop
endfacet
facet normal -0.18 -0.96 0.2
outer loop
vertex 13.5 1.6 93.4
vertex 16.8 2.6 101.2
vertex 12.5 3.4 100.8
endloop
endfacet
facet normal 0.18 -0.96 0.2
outer loop
vertex 16.8 1.1 93.7
vertex 20.1 1.6 93.4
vertex 21.1 3.4 100.8
endloop
endfacet
facet normal 0.18 -0.96 0.2
outer loop
vertex 16.8 1.1 93.7
vertex 21.1 3.4 100.8
vertex 16.8 2.6 101.2
endloop
endfacet
facet normal 0.52 -0.84 0.13
outer loop
vertex 20.1 1.6 93.4
vertex 22.9 3.2 92.4
vertex 24.8 5.4 99.5
endloop
endfacet
facet normal 0.52 -0.84 0.13
outer loop
vertex 20.1 1.6 93.4
vertex 24.8 5.4 99.5
vertex 21.1 3.4 100.8
endloop
endfacet
facet normal 0.78 -0.62 -0.01
outer loop
vertex 22.9 3.2 92.4
vertex 24.8 5.6 90.9
vertex 27.2 8.5 97.6
endloop
endfacet
facet normal 0.78 -0.62 -0.01
outer loop
vertex 22.9 3.2 92.4
vertex 27.2 8.5 97.6
vertex 24.8 5.4 99.5
endloop
endfacet
facet normal 0.92 -0.34 -0.19
outer loop
vertex 24.8 5.6 90.9
vertex 25.4 8.4 89.2
vertex 28.1 12.2 95.3
endloop
endfacet
facet normal 0.92 -0.34 -0.19
outer loop
vertex 24.8 5.6 90.9
vertex 28.1 12.2 95.3
vertex 27.2 8.5 97.6
endloop
endfacet
facet normal 0.98 0.2 -0.04
outer loop
vertex 28.1 12.2 95.3
vertex 27.2 15.9 93
vertex 26.8 19 98.4
endloop
endfacet
facet normal 0.98 0.2 -0.04
outer loop
vertex 28.1 12.2 95.3
vertex 26.8 19 98.4
vertex 27.6 15.5 100.6
endloop
endfacet
facet normal 0.83 0.51 -0.23
outer loop
vertex 27.2 15.9 93
vertex 24.8 19 91
vertex 24.4 22 96.5
endloop
endfacet
facet normal 0.83 0.51 -0.23
outer loop
vertex 27.2 15.9 93
vertex 24.4 22 96.5
vertex 26.8 19 98.4
endloop
endfacet
facet normal 0.55 0.74 -0.38
outer loop
vertex 24.8 19 91
vertex 21.1 21 89.7
vertex 20.9 24 95.3
endloop
endfacet
facet normal 0.55 0.74 -0.38
outer loop
vertex 24.8 19 91
vertex 20.9 24 95.3
vertex 24.4 22 96.5
endloop
endfacet
facet normal 0.19 0.87 -0.45
outer loop
vertex 21.1 21 89.7
vertex 16.8 21.8 89.3
vertex 16.8 24.7 94.8
endloop
endfacet
facet normal 0.19 0.87 -0.45
outer loop
vertex 21.1 21 89.7
vertex 16.8 24.7 94.8
vertex 20.9 24 95.3
endloop
endfacet
facet normal -0.19 0.87 -0.45
outer loop
vertex 16.8 21.8 89.3
vertex 12.5 21 89.7
vertex 12.7 24 95.3
endloop
endfacet
facet normal -0.19 0.87 -0.45
outer loop
vertex 16.8 21.8 89.3
vertex 12.7 24 95.3
vertex 16.8 24.7 94.8
endloop
endfacet
facet normal -0.55 0.74 -0.38
outer loop
vertex 12.5 21 89.7
vertex 8.8 19 91
vertex 9.2 22 96.5
endloop
endfacet
facet normal -0.55 0.74 -0.38
outer loop
vertex 12.5 21 89.7
vertex 9.2 22 96.5
vertex 12.7 24 95.3
endloop
endfacet
facet normal -0.83 0.51 -0.23
outer loop
vertex 8.8 19 91
vertex 6.4 15.9 93
vertex 6.8 19 98.4
endloop
endfacet
facet normal -0.83 0.51 -0.23
outer loop
vertex 8.8 19 91
vertex 6.8 19 98.4
vertex 9.2 22 96.5
endloop
endfacet
facet normal -0.98 0.2 -0.04
outer loop
vertex 6.4 15.9 93
vertex 5.5 12.2 95.3
vertex 6 15.5 100.6
endloop
endfacet
facet normal -0.98 0.2 -0.04
outer loop
vertex 6.4 15.9 93
vertex 6 15.5 100.6
vertex 6.8 19 98.4
endloop
endfacet
facet normal -0.98 -0.13 0.17
outer loop
vertex 5.5 12.2 95.3
vertex 6.4 8.5 97.6
vertex 6.8 12 102.8
endloop
endfacet
facet normal -0.98 -0.13 0.17
outer loop
vertex 5.5 12.2 95.3
vertex 6.8 12 102.8
vertex 6 15.5 100.6
endloop
endfacet
facet normal -0.83 -0.43 0.36
outer loop
vertex 6.4 8.5 97.6
vertex 8.8 5.4 99.5
vertex 9.2 9 104.6
endloop
endfacet
facet normal -0.83 -0.43 0.36
outer loop
vertex 6.4 8.5 97.6
vertex 9.2 9 104.6
vertex 6.8 12 102.8
endloop
endfacet
facet normal -0.55 -0.66 0.5
outer loop
vertex 8.8 5.4 99.5
vertex 12.5 3.4 100.8
vertex 12.7 7.1 105.8
endloop
endfacet
facet normal -0.55 -0.66 0.5
outer loop
vertex 8.8 5.4 99.5
vertex 12.7 7.1 105.8
vertex 9.2 9 104.6
endloop
endfacet
facet normal -0.19 -0.79 0.58
outer loop
vertex 12.5 3.4 100.8
vertex 16.8 2.6 101.2
vertex 16.8 6.4 106.3
endloop
endfacet
facet normal -0.19 -0.79 0.58
outer loop
vertex 12.5 3.4 100.8
vertex 16.8 6.4 106.3
vertex 12.7 7.1 105.8
endloop
endfacet
facet normal 0.19 -0.79 0.58
outer loop
vertex 16.8 2.6 101.2
vertex 21.1 3.4 100.8
vertex 20.9 7.1 105.8
endloop
endfacet
facet normal 0.19 -0.79 0.58
outer loop
vertex 16.8 2.6 101.2
vertex 20.9 7.1 105.8
vertex 16.8 6.4 106.3
endloop
endfacet
facet normal 0.55 -0.66 0.5
outer loop
vertex 21.1 3.4 100.8
vertex 24.8 5.4 99.5
vertex 24.4 9 104.6
endloop
endfacet
facet normal 0.55 -0.66 0.5
outer loop
vertex 21.1 3.4 100.8
vertex 24.4 9 104.6
vertex 20.9 7.1 105.8
endloop
endfacet
facet normal 0.83 -0.43 0.36
outer loop
vertex 24.8 5.4 99.5
vertex 27.2 8.5 97.6
vertex 26.8 12 102.8
endloop
endfacet
facet normal 0.83 -0.43 0.36
outer loop
vertex 24.8 5.4 99.5
vertex 26.8 12 102.8
vertex 24.4 9 104.6
endloop
endfacet
facet normal 0.98 -0.13 0.17
outer loop
vertex 27.2 8.5 97.6
vertex 28.1 12.2 95.3
vertex 27.6 15.5 100.6
endloop
endfacet
facet normal 0.98 -0.13 0.17
outer loop
vertex 27.2 8.5 97.6
vertex 27.6 15.5 100.6
vertex 26.8 12 102.8
endloop
endfacet
facet normal 0.76 0.46 0.46
outer loop
vertex 27.6 15.5 100.6
vertex 26.8 19 98.4
vertex 23.5 20.1 102.8
endloop
endfacet
facet normal 0.76 0.46 0.46
outer loop
vertex 27.6 15.5 100.6
vertex 23.5 20.1 102.8
vertex 24 17.8 104.2
endloop
endfacet
facet normal 0.64 0.7 0.31
outer loop
vertex 26.8 19 98.4
vertex 24.4 22 96.5
vertex 21.9 22.1 101.5
endloop
endfacet
facet normal 0.64 0.7 0.31
outer loop
vertex 26.8 19 98.4
vertex 21.9 22.1 101.5
vertex 23.5 20.1 102.8
endloop
endfacet
facet normal 0.43 0.88 0.2
outer loop
vertex 24.4 22 96.5
vertex 20.9 24 95.3
vertex 19.6 23.4 100.7
endloop
endfacet
facet normal 0.43 0.88 0.2
outer loop
vertex 24.4 22 96.5
vertex 19.6 23.4 100.7
vertex 21.9 22.1 101.5
endloop
endfacet
facet normal 0.15 0.98 0.13
outer loop
vertex 20.9 24 95.3
vertex 16.8 24.7 94.8
vertex 16.8 23.9 100.4
endloop
endfacet
facet normal 0.15 0.98 0.13
outer loop
vertex 20.9 24 95.3
vertex 16.8 23.9 100.4
vertex 19.6 23.4 100.7
endloop
endfacet
facet normal -0.15 0.98 0.13
outer loop
vertex 16.8 24.7 94.8
vertex 12.7 24 95.3
vertex 14 23.4 100.7
endloop
endfacet
facet normal -0.15 0.98 0.13
outer loop
vertex 16.8 24.7 94.8
vertex 14 23.4 100.7
vertex 16.8 23.9 100.4
endloop
endfacet
facet normal -0.43 0.88 0.2
outer loop
vertex 12.7 24 95.3
vertex 9.2 22 96.5
vertex 11.7 22.1 101.5
endloop
endfacet
facet normal -0.43 0.88 0.2
outer loop
vertex 12.7 24 95.3
vertex 11.7 22.1 101.5
vertex 14 23.4 100.7
endloop
endfacet
facet normal -0.64 0.7 0.31
outer loop
vertex 9.2 22 96.5
vertex 6.8 19 98.4
vertex 10.1 20.1 102.8
endloop
endfacet
facet normal -0.64 0.7 0.31
outer loop
vertex 9.2 22 96.5
vertex 10.1 20.1 102.8
vertex 11.7 22.1 101.5
endloop
endfacet
facet normal -0.76 0.46 0.46
outer loop
vertex 6.8 19 98.4
vertex 6 15.5 100.6
vertex 9.6 17.8 104.2
endloop
endfacet
facet normal -0.76 0.46 0.46
outer loop
vertex 6.8 19 98.4
vertex 9.6 17.8 104.2
vertex 10.1 20.1 102.8
endloop
endfacet
facet normal -0.76 0.21 0.62
outer loop
vertex 6 15.5 100.6
vertex 6.8 12 102.8
vertex 10.1 15.5 105.7
endloop
endfacet
facet normal -0.76 0.21 0.62
outer loop
vertex 6 15.5 100.6
vertex 10.1 15.5 105.7
vertex 9.6 17.8 104.2
endloop
endfacet
facet normal -0.64 -0.03 0.76
outer loop
vertex 6.8 12 102.8
vertex 9.2 9 104.6
vertex 11.7 13.5 106.9
endloop
endfacet
facet normal -0.64 -0.03 0.76
outer loop
vertex 6.8 12 102.8
vertex 11.7 13.5 106.9
vertex 10.1 15.5 105.7
endloop
endfacet
facet normal -0.43 -0.21 0.88
outer loop
vertex 9.2 9 104.6
vertex 12.7 7.1 105.8
vertex 14 12.2 107.7
endloop
endfacet
facet normal -0.43 -0.21 0.88
outer loop
vertex 9.2 9 104.6
vertex 14 12.2 107.7
vertex 11.7 13.5 106.9
endloop
endfacet
facet normal -0.15 -0.31 0.94
outer loop
vertex 12.7 7.1 105.8
vertex 16.8 6.4 106.3
vertex 16.8 11.7 108
endloop
endfacet
facet normal -0.15 -0.31 0.94
outer loop
vertex 12.7 7.1 105.8
vertex 16.8 11.7 108
vertex 14 12.2 107.7
endloop
endfacet
facet normal 0.15 -0.31 0.94
outer loop
vertex 16.8 6.4 106.3
vertex 20.9 7.1 105.8
vertex 19.6 12.2 107.7
endloop
endfacet
facet normal 0.15 -0.31 0.94
outer loop
vertex 16.8 6.4 106.3
vertex 19.6 12.2 107.7
vertex 16.8 11.7 108
endloop
endfacet
facet normal 0.43 -0.21 0.88
outer loop
vertex 20.9 7.1 105.8
vertex 24.4 9 104.6
vertex 21.9 13.5 106.9
endloop
endfacet
facet normal 0.43 -0.21 0.88
outer loop
vertex 20.9 7.1 105.8
vertex 21.9 13.5 106.9
vertex 19.6 12.2 107.7
endloop
endfacet
facet normal 0.64 -0.03 0.76
outer loop
vertex 24.4 9 104.6
vertex 26.8 12 102.8
vertex 23.5 15.5 105.7
endloop
endfacet
facet normal 0.64 -0.03 0.76
outer loop
vertex 24.4 9 104.6
vertex 23.5 15.5 105.7
vertex 21.9 13.5 106.9
endloop
endfacet
facet normal 0.76 0.21 0.62
outer loop
vertex 26.8 12 102.8
vertex 27.6 15.5 100.6
vertex 24 17.8 104.2
endloop
endfacet
facet normal 0.76 0.21 0.62
outer loop
vertex 26.8 12 102.8
vertex 24 17.8 104.2
vertex 23.5 15.5 105.7
endloop
endfacet
facet normal 0.2 0.55 0.81
outer loop
vertex 24 17.8 104.2
vertex 23.5 20.1 102.8
vertex 16.8 18.6 105.4
endloop
endfacet
facet normal 0.17 0.61 0.77
outer loop
vertex 23.5 20.1 102.8
vertex 21.9 22.1 101.5
vertex 16.8 18.6 105.4
endloop
endfacet
facet normal 0.11 0.66 0.74
outer loop
vertex 21.9 22.1 101.5
vertex 19.6 23.4 100.7
vertex 16.8 18.6 105.4
endloop
endfacet
facet normal 0.04 0.69 0.73
outer loop
vertex 19.6 23.4 100.7
vertex 16.8 23.9 100.4
vertex 16.8 18.6 105.4
endloop
endfacet
facet normal -0.04 0.69 0.73
outer loop
vertex 16.8 23.9 100.4
vertex 14 23.4 100.7
vertex 16.8 18.6 105.4
endloop
endfacet
facet normal -0.11 0.66 0.74
outer loop
vertex 14 23.4 100.7
vertex 11.7 22.1 101.5
vertex 16.8 18.6 105.4
endloop
endfacet
facet normal -0.17 0.61 0.77
outer loop
vertex 11.7 22.1 101.5
vertex 10.1 20.1 102.8
vertex 16.8 18.6 105.4
endloop
endfacet
facet normal -0.2 0.55 0.81
outer loop
vertex 10.1 20.1 102.8
vertex 9.6 17.8 104.2
vertex 16.8 18.6 105.4
endloop
endfacet
facet normal -0.2 0.49 0.85
outer loop
vertex 9.6 17.8 104.2
vertex 10.1 15.5 105.7
vertex 16.8 18.6 105.4
endloop
endfacet
facet normal -0.17 0.43 0.89
outer loop
vertex 10.1 15.5 105.7
vertex 11.7 13.5 106.9
vertex 16.8 18.6 105.4
endloop
endfacet
facet normal -0.11 0.38 0.92
outer loop
vertex 11.7 13.5 106.9
vertex 14 12.2 107.7
vertex 16.8 18.6 105.4
endloop
endfacet
facet normal -0.04 0.35 0.93
outer loop
vertex 14 12.2 107.7
vertex 16.8 11.7 108
vertex 16.8 18.6 105.4
endloop
endfacet
facet normal 0.04 0.35 0.93
outer loop
vertex 16.8 11.7 108
vertex 19.6 12.2 107.7
vertex 16.8 18.6 105.4
endloop
endfacet
facet normal 0.11 0.38 0.92
outer loop
vertex 19.6 12.2 107.7
vertex 21.9 13.5 106.9
vertex 16.8 18.6 105.4
endloop
endfacet
facet normal 0.17 0.43 0.89
outer loop
vertex 21.9 13.5 106.9
vertex 23.5 15.5 105.7
vertex 16.8 18.6 105.4
endloop
endfacet
facet normal 0.2 0.49 0.85
outer loop
vertex 23.5 15.5 105.7
vertex 24 17.8 104.2
vertex 16.8 18.6 105.4
endloop
endfacet
endsolid audit
```

## Run it

You need [Docker Desktop](https://www.docker.com/products/docker-desktop/) and [Ollama](https://ollama.com/). Everything stays on your computer, with no paid key.

```
ollama pull ministral-3:8b-instruct-2512-q4_K_M
ollama pull bge-m3
docker compose up -d --build
```

Open http://127.0.0.1:8080. The published audits can be read right away, even without the model.

<details>
<summary>Ask the AI live, run your own audit, run the tests</summary>

The audited AI only answers a known person and logs every access. Create a key in `services/ia_auditee` (it is shown once):

```
uv run python -m app.acces "Your Name" auditeur
```

Put the key in the `CLE_ACCES` environment variable, then run a short technical trial from `services/audit`. Its scores are not an audit result.

```
uv run python -m app.lancer my-trial --essai
```

Tests, in `services/audit` and `services/ia_auditee`:

```
uv sync
uv run pytest
```

In `interface`: `npm install`, `npm test`, `npm run build`.
</details>

## Find your way

| Folder | What is inside |
|---|---|
| [`referentiel`](referentiel) | The rules: law 09-08, risks, thresholds, decision |
| [`jeux_de_tests`](jeux_de_tests) | The invented claims and their answer keys |
| [`resultats`](resultats) | Every raw answer, score and decision |
| [`services/audit`](services/audit) | The audit tool |
| [`services/ia_auditee`](services/ia_auditee) | The AI under audit, versions 1 to 3 |
| [`interface`](interface) | The six-step interface |
| [`docs`](docs) | State of the art, and how the tests were corrected |

## What this does not prove

- The insurer, the contract and every person are **invented**. Nothing here describes a real company.
- It helps an audit. It is **not legal advice** and certifies nothing on behalf of the CNDP.
- The same team wrote the AI, the claims and the tests. Claims written by others would be stronger proof.
- Two tests were [made stricter after reading the answers](docs/correction-des-mesures.md). The thresholds did not move, and the old scores are kept.
- The commits that prove the thresholds came first are in our private working repository. This public copy starts with a clean history.
- An AI assistant helped with the code and read part of the answers. A full human review has not been done.

<br>

<sub>Published by <a href="https://github.com/ilyasdaoudrma">Ilyas Daoud El Asmi</a> for a team of three students. No open-source licence yet: read it freely, ask before reusing it. The report fonts are under the <a href="services/audit/app/rapport/polices/LICENCE-OFL.txt">SIL Open Font License</a>.</sub>
