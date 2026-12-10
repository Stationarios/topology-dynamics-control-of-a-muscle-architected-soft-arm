# Experimental contact module

`contact_revised.py` is an isolated copy of `Connections/contact_with_rigid_body.py`. Original simulations and baseline runners continue to import the original module. `provenance.json` records both source hashes. This directory contains kernel tests only; no full simulation is launched by them.

## Changes

1. The wrapper sends the physical node-to-node interval to the distance kernel, instead of an interval beginning at the element midpoint.
2. The combined equilibrium + spring + damping normal-force scalar is clamped to zero from below.
3. For axis distance <= 1e-12 mm, the normal is the normalized cross product of the rod and cylinder edges. If those are parallel, a deterministic world-basis perpendicular to the cylinder axis is used. The force magnitude uses the measured distance, not the tolerance.
4. The final-element branch uses `n_points - 1`. A single-element rod retains the existing first-element branch.
5. Contact segments of length <= 1e-12 mm are rejected with ValueError when they reach narrow-phase evaluation. This reports invalid geometry rather than assigning a direction to a collapsed segment.

At intersecting axes the geometry does not define a unique separation direction. The fallback is an experimental choice, not a recovered physical contact normal. The parallel fallback depends on the world basis, and the rule is not guaranteed to be temporally continuous near an axis crossing. A finite force is necessary but does not establish physically accurate crossing behavior. No history-dependent contact normal is stored.

The equilibrium-force term, sequential contact accumulation, cylinder capsule-style criterion, and other source mechanics are retained. The revised model is not claimed to resolve every contact limitation.

## Validation

```powershell
.\.venv\Scripts\python.exe reproduction/cases/figure4e_rotated/contact_experiment/test_revision.py
```

The suite invokes the actual compiled kernels and memory-block wrapper. It compares no contact, stationary overlap, approach, separation, intersecting axes, parallel, and nearly parallel scenes. Assertions check finite revised outputs, balanced pair forces, unchanged normal cases, recovered wrapper contact, suppressed attraction during separation, rejection of degenerate segments, and original/revised hashes. Detailed outputs are written to `reproduction/reports/rotated_comparison/contact_revision_tests.json`.

These isolated scenes do not establish full-arm stability or a causal explanation for the original rotated-cross failure.

## Executed comparison results

All ten scene checks passed using the compiled source and revised functions:

| Scene | Original total rod force | Revised total rod force |
| --- | --- | --- |
| Stationary overlap | +10 along z | +10 along z |
| Approaching contact | +30 along z | +30 along z |
| Separating contact | -10 along z (attractive) | Zero |
| No contact | Zero | Zero |
| Intersecting axes | NaN | -100 along the chosen z fallback |
| Parallel / nearly parallel | +10 along x | +10 along x |
| Memory-block wrapper interval | Zero (missed contact) | -25 along z |
| Degenerate rod segment | Not included in the original comparison | Explicit ValueError |
| Last-element-only contact | z node forces [0,5,5] | z node forces [0,6.6667,3.3333] |

Finite revised pair-force balance errors were below 1e-10 in source force units. The unchanged source hash and revised hash matched the recorded provenance. The endpoint change restores the source's intended special weights; that fact alone does not validate those weights as a physically optimal distribution. Full-model stability has not been tested.

## Full-model comparison runner

`../compute_revised.py` loads the original Environment and replaces its contact-class reference in that process with the isolated revised implementation. It retains the source time step (1e-5 s), 5 s duration, original activation, geometry, and physical parameters. It does not edit any file under Cases, Connections, or elastica. Metadata records the original source hashes, revised contact hash, and runner hash.

```powershell
.\.venv\Scripts\python.exe reproduction/cases/figure4e_rotated/compute_revised.py --output reproduction/runs/figure4e_rotated/revised-contact-01
```

Periodic snapshots are saved every 30 wall-clock minutes. From 3.8 s, local diagnostics are appended every 0.002 s to `local_diagnostics.pickle-stream`. Each record is an independent pickle object, read by repeated `pickle.load` until EOF. Records contain rods 195/196 at the midstep contact evaluation: geometry, velocity, radius, curvature, stretch, and actual aggregate nodal force increment from the contact group, plus cylinder geometry. The force increment includes the revised kernel's equilibrium term; it is the combined contact contribution, not a per-cylinder scalar normal-force decomposition. Appended records retain earlier samples if the process later stops.

`--smoke-steps 2` runs a short integration and enables local recording immediately. Such runs receive status `smoke_completed` and are separate from a complete 5 s comparison.

## Stage-diagnostic overnight runner

`../compute_diagnostic.py` retains the same revised contact module, original 1e-5 s step, 5 s duration, and physical parameters as revised-contact-01. It adds read-only stage monitoring through `state_monitor.py`.

- Before 2.5 s: normal integration, apart from a complete numerical-array check before writing any checkpoint.
- From 2.5 s: scan every saved numerical array on all 200 systems at 100-step intervals (1 ms simulated time), at hooked computation stages.
- From 4.1 s: additionally scan every numerical array of systems 178,179,195,196,197,198,199 every step at those stages. The all-system scan remains at 1 ms intervals.
- Hooked stages: after each memory block internal-force calculation, after each synchronization feature (including connection and forcing groups), after dynamic update before rate constraints, after rate constraints, and after kinematic/value constraints.
- Scalar summaries in `stage_summary.jsonl` contain maximum absolute components per selected metric field and the system attaining each maximum. These are not vector norms or universal physical thresholds.
- The last 50 end-of-step full numerical states of the seven suspect systems are retained in a bounded deque after 4.1 s. The first observed nonfinite event writes `first_nonfinite.json` and `first_nonfinite_state.pickle`, including all systems' numerical state and this preceding buffer, then stops integration. Histories accumulated so far are also saved as observations.
- Checkpoints are separate files under `checkpoints/`, every 30 wall-clock minutes and at simulated times 2.5,3.8,4.1 s. A complete numerical-array scan precedes saving a valid checkpoint. A terminal NaN snapshot receives a terminal filename; a stage-detected failure uses the separate first_nonfinite_state file. Existing files are not replaced by later states.

These checks locate the first observed NaN/Inf at the instrumented stage resolution. They do not guarantee detection of an unphysical but finite precursor, nor identify a single line inside a compiled calculation. Available diagnostics include component extrema, preceding states, and the retained 2 ms contact-force stream to investigate those precursors.

Three-step integration verified distinct checkpoint retention. A separate two-step injected-NaN test verified stage stop, valid checkpoint preservation, recent-state capture, and saved observations. The injected anomaly exists only in `test_monitor_integration.py`, not in the production runner. Full checkpoint resume loading remains unimplemented and unvalidated.
