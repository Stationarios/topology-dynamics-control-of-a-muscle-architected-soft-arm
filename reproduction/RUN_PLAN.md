# Baseline run plan

Use two concurrent simulation slots. Assign shorter independent cases to daytime and long independent cases to overnight slots. Each case saves observations before plotting.

The repository lists 14 case groups with 18 entry scripts: Figure3a/b/c each have Inject and Transport stages, and Figure4e has two object orientations. Transport requires the corresponding Inject restart state. The separate runner must save full restart state for these chains in addition to sampled observations.

| Case group | Upstream runtime | Local planning range | Assignment |
| --- | --- | --- | --- |
| SquidTentacle | 3 min | Measured 7.2 min | Complete |
| Figure2c | 2 h | Measured 5.94 h | Complete; plots exported |
| Figure4a | 1.5 h | Measured 4.35 h | Complete; grasp plots exported |
| Figure2e | 2 h | 4–6 h | Running |
| Figure3a | 1 h Inject + 1 h Transport | 4–6 h total | Inject running; Transport chained |
| Figure3b | 1 h Inject + 1 h Transport | 4–6 h total | After Figure3a |
| Figure3c | 1 h Inject + 1 h Transport | 4–6 h total | After chain support is checked |
| Figure4e | 1.5 h listed for the group | Budget 3–4.5 h per orientation | Daytime; run both orientations |
| Figure4f | 2.5 h | 5–7.5 h | Overnight |
| Figure4g | 2.5 h | 5–7.5 h | Overnight |
| Figure4i | 3 h | 6–9 h | Overnight |
| SIFigure9 | 3 h | 6–9 h | Overnight; mechanism validation |
| SIFigure10b | 2.5 h | 5–7.5 h | Overnight or later batch |
| SIFigure11a | 1.5 h | 3–4.5 h | Daytime or later batch |

Local ranges provisionally use 2–3 times the upstream timings. Update them from measured completion times. Figure4e's upstream timing does not specify whether it covers one or both orientations.

## Dispatch order

1. Finish and inspect Figure2c and Figure4a.
2. Fill daytime slots with Figure2e and Figure3a Inject → Transport; use Figure4e as an independent alternative.
3. At night, prioritize Figure4i and SIFigure9. If less than 6–9 hours is available, use Figure4f and Figure4g instead.
4. Continue with remaining Figure3 chains, Figure4e orientations, and supplementary cases.
5. Select additional parameter experiments after inspecting the baseline results.

Each slot receives a new task after its previous run is saved and checked. Figure3a Transport is automatically chained after a successful Inject stage. Other cases are dispatched separately. Source case identifiers are used until their published-figure mapping is verified.

