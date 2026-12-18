---
name: stl-from-prompt
description: "Use when producing 3D-printable STL files or setting up CAD."
version: 0.2.0
author: Hermes Agent
license: MIT
---

# STL from a prompt (3D-printable parts)

Use when the user asks for a 3D model / STL ("make me a bracket", "a phone stand that prints"),
or asks how to give the agent CAD capability.

## Setup

- **OpenSCAD Nightly** (the 2021.01 "stable" lacks the Manifold backend):
  - Windows: `winget install --id OpenSCAD.OpenSCAD.Nightly -e`
  - Debian/Ubuntu: `apt install openscad` (or grab a nightly build if the distro package is old)
  - macOS: `brew install --cask openscad`
- **MCP server:** `uvx openscad-mcp` (PyPI `openscad-mcp`, by RobertCoop, MIT). It reads
  `OPENSCAD_PATH` (path to the `openscad` executable, when not on PATH) and `MCP_TEMP_DIR`
  (scratch dir for renders/exports; defaults to `/tmp`, so set it on Windows) from the
  environment. Both are optional.
  - Manual registration: `hermes mcp add openscad --env "OPENSCAD_PATH=..." "MCP_TEMP_DIR=..." --command uvx --args openscad-mcp`.
    Put `--env` **before** `--args`, because `--args` is greedy and swallows anything after it
    into the server argv (check with `grep -A8 'openscad:' $HERMES_HOME/config.yaml`).
  - First run of `uvx openscad-mcp` downloads the package and can exceed the 30 s connect
    timeout — warm the cache with `uvx openscad-mcp --help` first.
  - The server's tools show up in a session as names starting `mcp__openscad__`. They only
    appear after the session reconciles/restarts — an already-open chat cannot call them yet;
    use the CLI fallback below meanwhile.
  - Confirm with `hermes mcp test openscad` (expect `Connected ... Tools discovered: 12`).
- **Headless PNG preview** works with the OpenSCAD CLI:
  `openscad -o part.png --imgsize=800,600 --viewall --autocenter --camera 0,0,0,55,0,25,300 part.scad`
  (~0.3 s). Use it for the visual check.
- **Mesh gate:** `uv run --with trimesh python scripts/check_stl.py part.stl --expect 60,40,6`
  (run from the project dir; `uv run --with` avoids a global install).
- **Headless STL export:**
  `openscad -o part.stl --export-format binstl --backend Manifold part.scad` — stdout prints
  `Top level object is a 3D object (manifold)`, `Genus: 2`, `Status: NoError`; a `Genus`
  matching the hole count is a quick sanity signal.

## As a plugin

This skill ships in the portable Hermes plugin `mkokes/hermes-stl-cad`:

- Install: `hermes plugins install mkokes/hermes-stl-cad --enable`
- The skill loads read-only and is namespaced `stl-cad:stl-from-prompt`.
- `mcp.json` in the plugin root auto-registers the `openscad` stdio server (`uvx openscad-mcp`)
  with `OPENSCAD_PATH` and `MCP_TEMP_DIR` forwarded from the user's shell or agent `.env`
  when set. The server's tools are `mcp__openscad__*`.
- A same-named server in the user's `config.yaml` wins over the package's entry.
- Update with `hermes plugins update stl-cad`; remove with `hermes plugins remove stl-cad`.

## When to Use

- A request to create / design / fix an STL or any 3D-printable part, or to explain how to get
  from a description to a printable file.
- Setting up CAD / 3D-printing capability for the agent (OpenSCAD, build123d, a CAD MCP server).
- Not for generative 3D art, scenes or characters — that is a Blender / mesh-tool session.

## Default path: code-driven CAD, not generative mesh

A part is a **text source file with exact mm dimensions**, and the STL is its build product.

1. **Primary — OpenSCAD + `openscad-mcp`.** Source is a `.scad` (named params at the top),
   diffable, regenerable with `-D key=val`. The MCP (RobertCoop/openscad-mcp, MIT, PyPI
   `openscad-mcp`, run via `uvx`) exposes render-with-scale-bar, `measure` (bbox/volume/
   watertight), `validate`/`printability` (overhangs, thin walls, islands) and STL/3MF export.
   See Setup above.
2. **Runner-up — `build123d-mcp`** (Apache-2.0, PyPI `build123d-mcp`, Python 3.11–3.14) when
   the part needs real B-rep (fillets, chamfers) or a **STEP** alongside the STL, or as the
   Python equivalent of the scad fallback.
3. **Zero-MCP fallback — CLI + trimesh gate.** Skill writes `.scad`, runs
   `openscad -o out.stl --export-format binstl -D 'w=20' part.scad`, then a ~40-line `trimesh`
   check (`is_watertight`, `volume`, `bounds`, winding). Works on Linux, macOS and Windows.
4. **Organic shapes only — Blender.** `blender -b -P script.py` with `bpy.ops.wm.stl_export`,
   or the official Hermes `blender` plugin (Blender 5.1+). Blender is for figurines/reliefs and
   mesh cleanup, not toleranced parts.

**Do not reach for text/image-to-3D (Meshy, Tripo, Hunyuan3D, TRELLIS) for printable parts.**
Their own docs say generated meshes usually need post-processing, and the "make printable"
repair + resize step is a paid tier. They are asset generators for figurines, not part
sources.

## Rules (always)

- **State the units: mm, everywhere.** STL carries no units; a "10" that meant inches is a
  silent 2.5x scale bug.
- **Never call a part printable from a render.** Rendered views are a design check. Before
  saying done: export the STL and run a mesh check — watertight, non-manifold edge count,
  volume > 0, plausible bounds. Optionally slice it headless (OrcaSlicer/PrusaSlicer CLI): a
  clean slice is the strongest "it will print" signal short of printing.
- **OpenSCAD exits 0 on an unknown module or a failed assertion** — check stderr for
  `WARNING`/`ERROR` rather than trusting the exit code, and diff the reported bounds against
  the intent.
- **Verify the numbers you were asked for, not just the shape**: measure the bbox and each hole
  diameter against the request; `$fn` low enough makes a "5 mm hole" print 4.6 mm.
- **FDM design rules live in the MCP's `reference` tool when it is loaded** (fastener sizes,
  clearance, bearings) or `references/tooling-options.md` otherwise. Defaults: min wall
  ~0.8–1.2 mm, hole clearance +0.2–0.4 mm (M3 ≈ 3.4 mm), overhangs under 45°, one part per
  file.
- Keep the `.scad` / `.py` in the repo next to the STL; the source is the editable artifact.

## Working loop

intent → mm parameters → write `.scad` (params on top) → render views → measure → validate
printability → export STL (prefer 3MF when the toolchain accepts it — it carries units) →
`trimesh` gate → report path + the measured dimensions.

## References

- `templates/parametric_part.scad` — starter with named mm params (w/d/h, corner_r, holes,
  hole_d, hole_span); regenerate variants with `-D 'w=80' -D 'holes=0'`. Copy it next to the STL.
- `templates/part_build123d.py` — same part in build123d (B-rep, fillets, STL + STEP).
- `scripts/check_stl.py` — the trimesh gate: watertight, winding, volume > 0, non-manifold edge
  count, degenerate faces, optional `--expect X,Y,Z` bbox match. Exit 0 = pass, 1 = fail. JSON out.
- `references/fdm-rules.md` — default FDM design rules (min wall, hole clearance, overhangs,
  `$fn` vs hole size) when the `reference` tool is not loaded.
- `references/tooling-options.md` — the ranked comparison (MCPs, CAD kernels, generative
  services, sources) the choice above came from.
