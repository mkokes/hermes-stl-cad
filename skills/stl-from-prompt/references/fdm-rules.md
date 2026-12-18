# FDM design rules (defaults when no `reference` tool is loaded)

Quick defaults for the parts this skill makes. Use the MCP `reference` tool for sourced tables
(metric fasteners, heat-set inserts, bearings) when the session has it.

| Feature | Rule | Why |
|---|---|---|
| Units | **mm, always** | STL carries no units; an inch that meant mm is a 25.4× scale bug |
| Min wall | 0.8–1.2 mm (≥ 2–3 nozzle widths at 0.4 mm) | thinner walls print as gaps |
| Min feature | 0.4 mm | below nozzle resolution |
| Hole clearance | +0.2–0.4 mm on the nominal (M3 ≈ 3.4 mm, M4 ≈ 4.4 mm) | holes shrink; printed circles are polygons |
| Hole circle resolution | `$fn = 64` for Ø5–10; `$fn = 32` for small; `$fn = 96+` for Ø20+ | low `$fn` makes a "5 mm hole" measure 4.6 mm across flats |
| Overhang | ≤ 45° from vertical without supports | FDM bridges/overhangs sag |
| Bridges | ≤ 10–15 mm straight span | longer needs support |
| Clearance between mating parts | 0.2–0.3 mm slip fit, 0.1 mm press fit | printer tolerance |
| Snap/flex features | 0.6–1.0 mm thick living hinge; gap 0.3 mm | needs thin section + clearance |
| Aspect ratio | tall thin features: keep H < 4× base width | stability / bed adhesion |
| Orientation | flat face on the bed; minimise supports; layer lines along the weak axis | strength + surface |

Validation order for every part: export STL → `check_stl.py` (watertight, 0 non-manifold edges,
volume > 0, bbox matches intent) → measure requested features (hole Ø, spans) → report.
