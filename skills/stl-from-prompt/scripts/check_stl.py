#!/usr/bin/env python3
"""STL/3MF mesh gate — exit 1 unless the file is plausibly printable.

Usage:  uv run --with trimesh python scripts/check_stl.py part.stl [--expect 60,40,6] [--tol 0.5]

Checks: loads, has faces, is_watertight, winding consistent, volume > 0,
non-manifold edge count == 0, plausible bbox (and optional expected mm size).
Prints a machine-readable summary; exit code 0 = pass, 1 = fail.
"""
import sys, json, argparse

try:
    import trimesh
    import numpy as np
except ImportError:
    sys.exit("trimesh not available — run with: uv run --with trimesh python scripts/check_stl.py <file>")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("path")
    ap.add_argument("--expect", help="expected bbox in mm: X,Y,Z (order-insensitive tolerance check)")
    ap.add_argument("--tol", type=float, default=0.5, help="mm tolerance on expected bbox (default 0.5)")
    a = ap.parse_args()

    m = trimesh.load(a.path, force="mesh")
    if isinstance(m, trimesh.Scene):
        m = trimesh.util.concatenate(tuple(m.geometry.values()))
    faces = len(m.faces)
    extents = [round(float(x), 3) for x in m.extents]
    bounds = [[round(float(v), 3) for v in row] for row in m.bounds]
    volume = float(m.volume) if faces else 0.0
    edges = m.edges_sorted
    uniq, counts = np.unique(edges, axis=0, return_counts=True)
    non_manifold = int((counts != 2).sum())
    degenerate = int((m.area_faces <= 1e-12).sum())

    report = {
        "path": a.path,
        "faces": int(faces),
        "watertight": bool(m.is_watertight),
        "winding_consistent": bool(m.is_winding_consistent),
        "volume_mm3": round(volume, 2),
        "extents_mm": extents,
        "bounds_mm": bounds,
        "non_manifold_edges": non_manifold,
        "degenerate_faces": degenerate,
        "euler_number": int(m.euler_number),
    }

    problems = []
    if faces == 0: problems.append("no faces")
    if not report["watertight"]: problems.append("not watertight")
    if not report["winding_consistent"]: problems.append("winding inconsistent")
    if volume <= 0: problems.append("volume <= 0")
    if non_manifold: problems.append(f"{non_manifold} non-manifold edges")
    if degenerate: problems.append(f"{degenerate} degenerate faces")
    if a.expect:
        want = sorted(float(x) for x in a.expect.split(","))
        got = sorted(extents)
        if any(abs(g - w) > a.tol for g, w in zip(got, want)):
            problems.append(f"bbox {extents} != expected {a.expect} (tol {a.tol} mm)")

    report["problems"] = problems
    report["pass"] = not problems
    print(json.dumps(report, indent=2))
    return 0 if report["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
