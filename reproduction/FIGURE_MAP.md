# Source cases and published figures

This table uses the final PNAS paper and its supplementary PDF in `original_material/`. Source identifiers follow directory names. Match tasks through active forcing calls, object geometry, restart stages, and SI Table S6.

## Case map

| Source case | Published comparison | Evidence | Post-processing |
| --- | --- | --- | --- |
| SquidTentacle | SI S8b–d, SI p. 20 | Transverse-driven strike, passive longitudinal/oblique tissues, 80 ms duration | Length and relative extension velocity; extension snapshots |
| Figure2c | Main Fig. 3C, uniform-actuation sequence family | OM ramp 0–3 s, LM ramp from 1.5 s, opposite OM ramp from 4.1 s; Table S6 Fig. 3 | Surface snapshots, material orientation, link/writhe/twist |
| Figure2e | Main Fig. 3C, alternate LM-side sequence | Same temporal templates as Figure2c; active LM rods change from 1/2/8 to 4/5/6 | Same as Figure2c; compare the two activation sides |
| Figure3a/Inject → Transport | Main Fig. 4A | Initial LM bend through 3 s; longitudinal/transverse stiffening front from 3.1 s, tau=0.0055 | Bend propagation snapshots, curvature map, bend-speed profile |
| Figure3b/Inject → Transport | Main Fig. 4B | Initial planar bend followed by LM pulse, start 2.2 s, end 3 s, tau=0.01, peak 0.5 | Planar snapshots and traveling bending-curvature packet |
| Figure3c/Inject → Transport | Main Fig. 4C | LM pulse peak 0.8, tau=0.01, combined with OM pulse peak 0.3, tau=0.005 | 3D snapshots, bending and twist-curvature maps |
| Figure4a | Main Fig. 5A; topology comparison Fig. 5B | Proximal OM ramp 0.2, 0.5 s rise; LM front from 1 s, tau=0.02, peak 0.3; cylindrical target radius 14 mm, length 80 mm | Arm and target surfaces in fixed-view frames; axial projection; topology curves |
| Figure4e/GraspCross | Main Fig. 5E, cross-shaped object | Cross-object grasping branch | Include every object component; match final shape and wrapping |
| Figure4e/GraspRotatedCross | Main Fig. 5E, rotated cross | Rotated-object branch | Same view and scale as GraspCross |
| Figure4f | Main Fig. 5F | R-OM relaxation at 4.5 s, opposite OM activation from 6.1 s; Table S6 manipulation sequence | Arm/object motion sequence; object pose over time |
| Figure4g | Main Fig. 5G–H | OM relaxation from 4.5 s; LM relaxation front from 6 s | Object transport frames and spatial bending-curvature profiles |
| Figure4i | Main Fig. 6A–B | Local LM positioning, bend wave, distal twist, distal grasping, then shortening; Table S6 Fig. 6 | Include obstacles and target; motion sequence and activation profiles |
| SIFigure9 | SI Fig. S10, SI p. 23 | Staggered longitudinal activation; start delayed by 0.8 s per muscle; no active OM forcing | Final helix, muscle activation map and orientation |
| SIFigure10b | SI Fig. S11b | Global LM ramp: rise 2 s from 1 s, peak 0.3; proximal OM ramp as in grasping | Arm/target snapshots; compare global ramp against Figure4a's traveling front |
| SIFigure11a | SI Fig. S12, friction comparison | Same environment as Figure4a except friction=0 and velocity damping=0 | Arm/target snapshots and sliding/contact measures; compare with Figure4a |

## Panel details and parameter differences

- Figure2c/e map to the two LM-side branches of Fig. 3C. Exact top/bottom assignment should follow the saved material orientation and the published schematic; it is not encoded reliably by the source names. The two branches can share a plotting pipeline.
- SI Table S6 lists LM 1/2/8 for grasping; Figure4a activates 4/5/6. Record the source indices and reconcile the azimuth convention when aligning material orientation. A camera rotation alone does not establish equivalence of muscle labels.
- Figure4g starts LM relaxation at 6 s, while Table S6 lists 6.5 s. Preserve the source setting for the baseline and label the difference in comparisons.
- Figure4f runs for 8 s. Table S6 includes subsequent activation intervals extending to 14 s; the stored baseline covers the earlier rotation sequence, not the full release interval.
- SIFigure11a changes both friction and contact velocity damping relative to Figure4a. Describe it as the source friction-control case with these two changed parameters.
- SI S9 is the winding-angle analysis. The directory named SIFigure9 instead implements staggered LM activation for SI S10; it is not an angle sweep. Main Fig. 5C–D is also a parameter sweep, so one default cylinder run does not reproduce that entire panel.

## Plotting conventions

Use actual callback times and a fixed camera, scale, and origin across each sequence. Include all target and obstacle callbacks. Reconstruct the arm envelope from transverse-ring coordinates, and retain a material marker when comparing twist or sucker orientation.

When a paper sequence has no frame timestamps, use uniformly selected saved times and label those times. For Fig. 4 transport cases, retain absolute restart time: Inject runs to about 3 s, then Transport adds about 2 s from the loaded state.

Topology comparisons require consistent centerline, material normal, and open-curve extension conventions. Use the definitions in the paper and SI before comparing numerical signs or magnitudes. A centerline image alone shows shape but not material twist.

## Reference locations

- Main PDF p. 5: Fig. 3, topological interpretation and uniform actuation.
- Main Fig. 4: active geometric transport; SI Table S6 supplies activation and preprocessing details.
- Main PDF p. 8: Fig. 5, cylindrical grasping, object variations, rotation, and transport.
- Main Fig. 6: reaching through obstacles and retrieval.
- SI p. 17: Table S6, activation sequences.
- SI p. 20: Fig. S8, squid validation.
- SI p. 23 onward: Fig. S10 and grasping controls S11/S12.

The table identifies comparison targets before computation. Each case report records the measured result and the parameters used in its run.

## Observed comparison outcomes

See [illustrated report](reports/comparison/comparison_report.pdf) and [HTML version](reports/comparison/comparison_report.html) for all 15 runnable branches. Fourteen branches complete numerically; this count does not imply fourteen successful task reproductions. Figure4i's completed trajectory does not retrieve the target. Figure4e rotated remains numerically incomplete. Topology curves, signed curvature profiles, speed validation, and full parameter sweeps remain separate quantitative comparisons.
