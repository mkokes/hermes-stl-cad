"""Tests for the trimesh mesh gate script `skills/stl-from-prompt/scripts/check_stl.py`."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

pytest.importorskip("trimesh")

REPO = Path(__file__).resolve().parents[1]
SCRIPT = REPO / "skills" / "stl-from-prompt" / "scripts" / "check_stl.py"
FIXTURES = Path(__file__).resolve().parent / "fixtures"
CUBE = FIXTURES / "cube.stl"
OPEN = FIXTURES / "open.stl"


def run_check(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        capture_output=True,
        text=True,
        cwd=str(REPO),
    )


def test_cube_passes_with_expected_extents():
    res = run_check(str(CUBE), "--expect", "2,2,2")
    assert res.returncode == 0, res.stdout + res.stderr
    report = json.loads(res.stdout)
    assert report["pass"] is True
    assert report["watertight"] is True
    assert report["non_manifold_edges"] == 0
    assert report["extents_mm"] == [2.0, 2.0, 2.0]
    assert report["problems"] == []


def test_open_mesh_fails_and_reports_problem():
    res = run_check(str(OPEN))
    assert res.returncode == 1, res.stdout + res.stderr
    report = json.loads(res.stdout)
    assert report["pass"] is False
    assert report["watertight"] is False
    assert report["problems"]
    assert any("watertight" in p for p in report["problems"])


def test_cube_with_wrong_expected_size_fails():
    res = run_check(str(CUBE), "--expect", "5,5,5")
    assert res.returncode == 1, res.stdout + res.stderr
    report = json.loads(res.stdout)
    assert report["pass"] is False
    assert any("bbox" in p for p in report["problems"])
