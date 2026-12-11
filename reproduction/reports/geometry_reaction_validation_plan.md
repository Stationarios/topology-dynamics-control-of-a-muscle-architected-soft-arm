# Geometry-reaction validation plan and progress

The full validation consists of four saved-state continuations, mechanical checks, and post-processing. The simulation source under Cases, Connections and elastica remains unchanged; the correction is isolated under reproduction.

| Run | Step | Interval | Purpose |
|---|---:|---|---|
| dropout-geometry-reaction-01 | 1e-5 s | original 3.6 s checkpoint to 5 s | Full interval and late material-spin/deformation check |
| dropout-geometry-reaction-half-02 | 5e-6 s | same seed through 3.81 s | Refine the original failure window |
| dropout-geometry-reaction-quarter-02 | 2.5e-6 s | same seed through 3.64 s | Third short-window resolution |
| dropout-geometry-reaction-eighth-01 | 1.25e-6 s | same seed through 3.64 s | Additional refinement after weak three-level convergence |

The earlier half-01 and quarter-01 refinements were superseded to align checkpoint times and source-filter application phases. They are not simulation-instability results. The full coarse run was not restarted. Initial state, damping, activation and source filter count per unit physical time are preserved. Refined checkpoints are on the original-step grid after the corresponding filter application; within-interval filter/force splitting still differs.

Mechanical checks include source straight-side torque agreement, zero resultant ring force, equal/opposite global reaction moment, rigid translation/rotation virtual work, nontrivial material-frame transformations, global-coordinate covariance, degenerate-geometry rejection, and closed material-roll-cycle work.

The automatic post-processing task is `validate_geometry_reaction.py --watch`. It records [progress](figure3a_connection_reaction/full_validation/progress.json), then generates final-state finite/positive/orthogonality checks, material-spin comparisons, time-refinement differences, central-line exports and a result report when all three runs end. Logs are under `reproduction/logs/figure3a/`, including `geometry-reaction-validation.*.log`. This document describes work in progress rather than a passed validation result.

The short 40 ms reaction experiment and its measured spin reduction are documented in [the correction record](figure3a_connection_reaction.md). Full numerical results will be in `geometry_reaction_validation.md`. The actual convergence trend must be inspected; numerical completion alone is insufficient.

The first three levels reduce position/director/energy differences only weakly, and the world-angular-velocity difference is nearly unchanged. The eighth-step short window is therefore included before making a precision claim. The automatic report compares all four levels.
