# hermes-stl-cad

A portable [Hermes Agent](https://hermes-agent.nousresearch.com/docs) plugin that turns a plain
chat prompt into a 3D-printable STL: an OpenSCAD design-rules skill plus the `openscad` MCP
server, bundled as an Agent Plugins v1 package.

> "make me a 60x40x6 mm plate with two 5 mm holes 40 mm apart" → `part.scad` + `part.stl`
> (measured, watertight, printable).

Generative text-to-3D services are **not** used for printable parts — the part is a text
source file with exact millimetre dimensions, exported with OpenSCAD and checked with a mesh
gate.

## Install

```bash
hermes plugins install mkokes/hermes-stl-cad --enable
```

The plugin is disabled after installation unless you pass `--enable` (or run
`hermes plugins enable stl-cad`).

Verify:

```bash
hermes plugins list
hermes plugins validate mkokes/hermes-stl-cad
```

Uninstall:

```bash
hermes plugins remove stl-cad
```

## Prerequisites

- **OpenSCAD Nightly** — the 2021.01 stable lacks the Manifold backend.
  - Windows: `winget install --id OpenSCAD.OpenSCAD.Nightly -e`
  - Debian/Ubuntu: `apt install openscad` (or a newer/nightly build)
  - macOS: `brew install --cask openscad`
- **uv / uvx** — runs the MCP server (`uvx openscad-mcp`). `uv` also provides `uv run --with trimesh`
  for the mesh gate.

## What it bundles

- **Skill `stl-from-prompt`** (`skills/stl-from-prompt/`): the working loop, FDM design rules,
  `check_stl.py` trimesh gate, and OpenSCAD / build123d templates. Loaded read-only as
  `stl-cad:stl-from-prompt`.
- **stdio MCP server `openscad`** (`mcp.json`): runs `uvx openscad-mcp` — the MIT-licensed
  [RobertCoop/openscad-mcp](https://github.com/RobertCoop/openscad-mcp) server on PyPI
  (render, measure, validate/printability, STL/3MF export). Its tools appear as
  `mcp__openscad__*`.
- A same-named `openscad` server in your own `config.yaml` wins over the package entry.

## Usage

Ask Hermes for a part in ordinary words:

```
make me a 60x40x6 mm plate with two 5 mm holes 40 mm apart
```

The skill writes a parametric `.scad`, renders a preview, exports the STL
(`openscad -o part.stl --export-format binstl --backend Manifold part.scad`) and runs the
trimesh gate (`scripts/check_stl.py part.stl --expect 60,40,6`) before reporting the file path
and measured dimensions.

### Smoke-test evidence

Reference run: 60×40×6 mm plate with two Ø5 mm through-holes 40 mm apart, exported with
`--backend Manifold`, checked with `scripts/check_stl.py`:

| Check | Result |
|---|---|
| Watertight | yes |
| Non-manifold edges | 0 |
| Bounding box | 60.0 × 40.0 × 6.0 mm |
| Volume | 14,164.76 mm³ (analytic 14,164.4 mm³) |

## Environment variables

Both are optional; `mcp.json` forwards them from your shell or agent `.env` when set (unset
variables are not passed to the server).

| Variable | Purpose |
|---|---|
| `OPENSCAD_PATH` | Full path to the `openscad` executable when it is not on `PATH` (e.g. the Windows Nightly install directory). |
| `MCP_TEMP_DIR` | Scratch directory `openscad-mcp` uses for renders and exports. Defaults to `/tmp`, so set it on Windows. |

## License

MIT — see [LICENSE](LICENSE).

## Credits

- [openscad-mcp](https://github.com/RobertCoop/openscad-mcp) by RobertCoop (MIT) — the MCP server.
- [OpenSCAD](https://openscad.org/) — the CAD kernel and CLI (GPL-2.0).
- [trimesh](https://trimesh.org/) — the mesh gate (`check_stl.py`).
