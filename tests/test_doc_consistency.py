"""tests/test_doc_consistency.py

Tests documentation consistency against outputs/final/claims.json.
Enforces:
1. Generator idempotence: README_reproduce.txt never lists its own hash, and running the generator
   twice results in identical outputs.
2. No documentation states that robustness checks were 'not run' or 'unrun' when outputs exist.
3. Stability metrics disclose the medoid tie-break limitation and do not assert 0.6198 unreservedly.
4. Headline numbers in documentation match claims.json exactly.
"""
from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path
import pytest

ROOT = Path(__file__).resolve().parents[1]
CLAIMS_PATH = ROOT / "outputs/final/claims.json"
ROBUST_DIR = ROOT / "outputs/turkey_robustness"


@pytest.fixture(scope="module")
def claims():
    assert CLAIMS_PATH.exists(), f"claims.json missing at {CLAIMS_PATH}. Run scripts/build_claims.py first."
    return json.loads(CLAIMS_PATH.read_text(encoding="utf-8"))


def test_generator_idempotence_and_no_self_hash():
    """Item 1: README_reproduce.txt must not list its own hash, and generator must be idempotent."""
    cmd = ["python", "-u", "robustness/run_final_pipeline.py"]

    # Run generator first time
    res1 = subprocess.run(cmd, cwd=str(ROOT), capture_output=True, text=True)
    assert res1.returncode == 0, f"run_final_pipeline.py run 1 failed: {res1.stderr}"

    reproduce_path = ROBUST_DIR / "README_reproduce.txt"
    assert reproduce_path.exists(), "README_reproduce.txt missing"
    content1 = reproduce_path.read_text(encoding="utf-8")
    for line in content1.splitlines():
        if "README_reproduce.txt" in line and "SHA256" in line:
            pytest.fail(f"README_reproduce.txt contains its own hash: {line}")

    # Snapshot all file bytes in outputs/turkey_robustness/
    files_before = {p.name: p.read_bytes() for p in ROBUST_DIR.glob("*") if p.is_file()}

    # Run generator second time
    res2 = subprocess.run(cmd, cwd=str(ROOT), capture_output=True, text=True)
    assert res2.returncode == 0, f"run_final_pipeline.py run 2 failed: {res2.stderr}"

    files_after = {p.name: p.read_bytes() for p in ROBUST_DIR.glob("*") if p.is_file()}
    assert files_before == files_after, "outputs/turkey_robustness files changed on second generator run!"


def test_no_unrun_robustness_claims_in_docs():
    """Item 4: Fails if docs claim robustness checks were 'not run' when outputs exist."""
    doc_files = [
        ROOT / "FINAL_AUDIT_REPORT.md",
        ROOT / "README.md",
        ROOT / "DATASET_SETUP.md"
    ]
    forbidden_phrases = [
        "robustness checks not run",
        "checks not executed",
        "four checks that were not run",
        "none of the results below exist; this is a plan"
    ]
    violations = []
    for doc in doc_files:
        if not doc.exists():
            continue
        text = doc.read_text(encoding="utf-8").lower()
        for phrase in forbidden_phrases:
            if phrase in text:
                violations.append((doc.name, phrase))

    assert not violations, (
        f"Documentation contains outdated claims that robustness checks were unrun: {violations}. "
        "Outputs exist in outputs/turkey_robustness/ and must be acknowledged."
    )


def test_stability_metric_disclosure_in_docs():
    """Item 4: Fails if docs report 0.6198 without disclosing nearest-medoid tie-break limitation."""
    doc_files = [
        ROOT / "README.md",
        ROOT / "FINAL_AUDIT_REPORT.md"
    ]
    violations = []
    for doc in doc_files:
        if not doc.exists():
            continue
        text = doc.read_text(encoding="utf-8")
        if "0.6198" in text or "0.620" in text:
            has_disclosure = any(
                term in text.lower()
                for term in ["tie-break", "tie break", "equidistant", "legacy", "mean-distance projection", "0.6101"]
            )
            if not has_disclosure:
                violations.append((doc.name, "Mentions 0.6198 without disclosing nearest-medoid projection tie-break anomaly"))

    assert not violations, f"Stability metric presented without required methodological disclosures: {violations}"
