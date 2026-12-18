#!/usr/bin/env python3
"""build123d starter (B-rep, real fillets, STL + STEP) — the runner-up path.

Run:  uv run --with build123d python part_build123d.py
Needs Python 3.11-3.14.  Use when the part needs fillets/chamfers or a STEP
for Fusion/FreeCAD; otherwise prefer the OpenSCAD path (faster, simpler).
"""
from pathlib import Path
from build123d import *

# ---- parameters (mm) ----
W, D, H = 60.0, 40.0, 6.0
CORNER_R = 0.0     # sketch corner radius
HOLE_D = 5.0
HOLE_SPAN = 40.0   # centre-to-centre along X
EDGE_FILLET = 0.0  # 0 = sharp; try 1.0 for printed-friendly rounded top/bottom edges

with BuildPart() as p:
    with BuildSketch():
        if CORNER_R > 0:
            RectangleRounded(W, D, CORNER_R)
        else:
            Rectangle(W, D)
    extrude(amount=H)
    with BuildSketch(p.faces().sort_by(Axis.Z)[-1]):
        with Locations((-HOLE_SPAN / 2, 0), (HOLE_SPAN / 2, 0)):
            Circle(HOLE_D / 2)
    extrude(amount=-H, mode=Mode.SUBTRACT)
    if EDGE_FILLET > 0:
        fillet(p.edges().filter_by(Axis.Z), EDGE_FILLET)

out = Path("part")
export_stl(p.part, str(out.with_suffix(".stl")))
export_step(p.part, str(out.with_suffix(".step")))
print("wrote", out.with_suffix(".stl"), "and", out.with_suffix(".step"))
