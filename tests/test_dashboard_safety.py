"""Tests for Turkey ISKUR dashboard provenance, fail-closed safety gates, and self-test."""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from dashboard.app import OUT_DIR, _Cfg, load_turkey
from src.config import load_config


def test_turkey_dashboard_load_passes_on_valid_project_outputs():
    """Verify load_turkey succeeds with authentic dataset hash and outputs."""
    cfg = load_config()
    res = load_turkey(cfg)
    assert res["status"] == "ok"
    assert res["verified"] is True
    assert res["payload"]["geography"] == "Turkey"
    assert res["payload"]["not_maharashtra"] is True
    assert res["payload"]["n_valid_post_training_trajectories"] == 1546
    assert res["prevalence"] is not None
    assert "cluster_id" in res["prevalence"].columns
    assert len(res["prevalence"]) == 4


def test_turkey_dashboard_tampered_source_hash_fails_closed(tmp_path: Path):
    """If source file SHA-256 does not match recorded summary hash, dashboard refuses to load."""
    fake_project = tmp_path / "project"
    fake_project.mkdir()
    fake_out = fake_project.joinpath(*OUT_DIR)
    fake_out.mkdir(parents=True)
    fake_data = fake_project / "data" / "raw"
    fake_data.mkdir(parents=True)

    # Copy real summary and table
    real_cfg = load_config()
    real_out = Path(real_cfg.root).joinpath(*OUT_DIR)
    shutil.copy(real_out / "summary.json", fake_out / "summary.json")
    shutil.copy(real_out / "cluster_prevalence.csv", fake_out / "cluster_prevalence.csv")

    # Create a tampered source file
    tampered_source = fake_data / "TurkeyPublicUseData.dta"
    tampered_source.write_bytes(b"tampered content not matching original sha256")

    res = load_turkey(_Cfg(fake_project))
    assert res["status"] == "invalid"
    assert "Turkey source hash does not match" in res.get("reason", "")


def test_turkey_dashboard_outside_source_path_fails_closed(tmp_path: Path):
    """If summary input points outside the project root, load_turkey fails closed."""
    fake_project = tmp_path / "project"
    fake_project.mkdir()
    fake_out = fake_project.joinpath(*OUT_DIR)
    fake_out.mkdir(parents=True)

    summary = {
        "analysis_scope": "historical_turkey_iskur_2010_2013",
        "input": "../outside/secret.dta",
        "input_sha256": "dummy",
    }
    (fake_out / "summary.json").write_text(json.dumps(summary), encoding="utf-8")
    (fake_out / "cluster_prevalence.csv").write_text("cluster_id,n_trajectories\n1,100\n", encoding="utf-8")

    res = load_turkey(_Cfg(fake_project))
    assert res["status"] == "invalid"


def test_turkey_dashboard_missing_outputs_returns_missing(tmp_path: Path):
    """If summary.json or cluster_prevalence.csv is missing, returns status 'missing'."""
    fake_project = tmp_path / "empty_project"
    fake_project.mkdir()
    res = load_turkey(_Cfg(fake_project))
    assert res["status"] == "missing"


def test_turkey_dashboard_selftest_passes():
    """Verify that dashboard's embedded 22-check self-test executes cleanly and passes."""
    proc = subprocess.run(
        [sys.executable, "dashboard/app.py", "--self-test"],
        capture_output=True,
        text=True,
    )
    assert proc.returncode == 0, f"Self-test failed:\n{proc.stdout}\n{proc.stderr}"
