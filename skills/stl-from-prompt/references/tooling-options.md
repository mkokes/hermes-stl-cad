# Tooling options for agent-made STL files

Researched from live docs, GitHub/PyPI metadata and vendor pricing — re-verify star counts and
prices before quoting them to a third party.

## Code-driven CAD

| Stack | Notes |
|---|---|
| **OpenSCAD** (openscad/openscad, GPL-2.0) | Stable release is still 2021.01; **Nightly** (`OpenSCAD.OpenSCAD.Nightly`) has the Manifold backend. Headless export: `openscad -o out.stl --export-format binstl -D var=val part.scad` (`-o` extension selects stl/3mf/off/amf/dxf/svg/png). CSG only — no arbitrary-edge fillets without BOSL2. |
| **CadQuery / build123d** (Python, OpenCASCADE) | `export_stl` / `export_step` in a plain `python part.py`; cp314 Windows wheels exist. build123d is the active API-stable fork. Use for real B-rep features. |
| **Blender Python** (`bpy`) | `blender -b -P script.py`, `bpy.ops.wm.stl_export(filepath=...)`. Best for organic shapes and mesh repair; STL units are Blender units. |
| **FreeCAD Python** | Headless `FreeCADCmd` possible; `neka-nat/freecad-mcp` needs the FreeCAD **GUI open** with the add-on RPC server — not an unattended export path. |

## MCP servers (activity + STL export)

| Server | Licence | STL export | Notes |
|---|---|---|---|
| `RobertCoop/openscad-mcp` (PyPI `openscad-mcp`, `uvx openscad-mcp`) | MIT | yes (STL/3MF/AMF/DXF/SVG/PDF) | measure / validate / check interference-clearance / printability / fastener reference tools. Ships a Claude Code skill in `skills/openscad-design/SKILL.md`. Needs OpenSCAD ≥2021.01 (snapshots preferred); `MCP_TEMP_DIR` defaults to `/tmp` — set it on Windows; memory cap POSIX-only; PNG render is display-free unverified on Windows. |
| `pzfreo/build123d-mcp` | Apache-2.0 | yes + STEP/SVG/DXF | Python 3.11–3.14; build → render/measure → `last_error` repair loop. |
| `ahujasid/mcp-for-blender` (ex blender-mcp) | GPL-3.0 | via `execute_blender_code` → `bpy` | Needs Blender GUI open with the add-on server. |
| Official Blender Lab MCP, packaged as the Hermes `blender` plugin (`hermes plugins install blender`) | GPL-3.0-or-later / MIT wrapper | via bpy code execution | Blender 5.1+, add-on installed, loopback bridge :9876. |
| `neka-nat/freecad-mcp` | MIT | no (GUI RPC) | FreeCAD must be running. |
| `codeofaxel/Kiln` | AGPL-3.0 | design → check → slice → print | Also drives printers; heavier than needed for "give me an STL". |
| name collision | — | — | npm `openscad-mcp-server` is an unrelated project; PyPI `blender-mcp` is not Blender Lab's. |

## Generative text / image → 3D (not for parts)

- **Meshy** — remote MCP `https://mcp.meshy.ai/mcp` (OAuth), CLI for downloads, STL/3MF export. Print workflow: Print Check → **Make Printable** (repairs non-manifold/holes/thin walls, **paid plan**, discards texture) → Resize (paid). Free tier is CC BY 4.0. Docs: "most need some post-processing first."
- **Tripo** — Studio MCP + `Tripo-Developer/tripo-mcp` (stale upstream); free tier non-commercial. Same repair-then-slice story.
- **Local** — TRELLIS (≥16 GB VRAM, Linux-tested), Hunyuan3D-2 (6 GB shape-only but Maxwell/Pascal kernels are gone from current PyTorch CUDA builds). Not viable on an 8 GB Quadro M4000.
- Verdict: figurines, plaques, reliefs after repair; no tolerances, no mating features, no guaranteed wall thickness.

## Gates worth having after export

- `trimesh` — pure Python; `is_watertight`, `euler_number`, `volume`, `bounds`, `is_winding_consistent`, degenerate-face count. Works on Python 3.14. `pymeshlab` (cp314 Windows wheel) for heavier non-manifold repair.
- Slicer CLI — OrcaSlicer / PrusaSlicer can slice headless; a successful slice is the best cheap signal. Install OrcaSlicer from its GitHub release (no winget package found).
- `zhuyansen/awesome-3d-skills` — curated 3D-skill/MCP list with a 25-tool bake-off; picks it made: OpenSCAD-MCP-Server for a model to print, build123d-mcp for a STEP, mcp-for-blender for an editable scene. Note its finding that raw Blender Python from a model was slower but not wrong for a scene — a validator/measurer is what actually prevents silent garbage for a dimensioned part.
