# Changelog

## 0.1.0 — 2026-12-17

- Initial release: portable Agent Plugins v1 package `stl-cad`.
- Bundles the `stl-from-prompt` skill (OpenSCAD working loop, FDM design rules, `check_stl.py`
  trimesh gate, parametric templates, tooling references).
- Registers the `openscad` stdio MCP server via `uvx openscad-mcp` with optional
  `OPENSCAD_PATH` / `MCP_TEMP_DIR` pass-through.
- Adds pytest suite over `check_stl.py`, CI (Python 3.11/3.12), and Dependabot.
