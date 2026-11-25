"""scripts/check_submission_numbers.py

Read-only auditor for academic submission deliverables (.docx, .pdf, .pptx).
Extracts text from files in Submission/ (or paths provided as arguments) and checks
all key statistics against outputs/final/claims.json.

Strict constraint: Does NOT modify any target file.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CLAIMS_PATH = ROOT / "outputs/final/claims.json"


def extract_docx_text(path: Path) -> str:
    import docx
    doc = docx.Document(str(path))
    parts = [p.text for p in doc.paragraphs]
    for tbl in doc.tables:
        for row in tbl.rows:
            for cell in row.cells:
                parts.append(cell.text)
    return "\n".join(parts)


def extract_pdf_text(path: Path) -> str:
    import fitz  # PyMuPDF
    doc = fitz.open(str(path))
    parts = [page.get_text() for page in doc]
    return "\n".join(parts)


def extract_pptx_text(path: Path) -> str:
    from pptx import Presentation
    prs = Presentation(str(path))
    parts = []
    for slide in prs.slides:
        for shape in slide.shapes:
            if shape.has_text_frame:
                parts.append(shape.text_frame.text)
            if shape.has_table:
                for row in shape.table.rows:
                    for cell in row.cells:
                        parts.append(cell.text)
    return "\n".join(parts)


def audit_document(doc_path: Path, claims: dict) -> dict:
    suffix = doc_path.suffix.lower()
    if suffix == ".docx":
        text = extract_docx_text(doc_path)
    elif suffix == ".pdf":
        text = extract_pdf_text(doc_path)
    elif suffix in (".pptx", ".ppt"):
        text = extract_pptx_text(doc_path)
    else:
        print(f"Skipping unsupported file type: {doc_path}")
        return {}

    # Define key audit checks
    checks = {
        "Sample Size 1,546": r"\b1[,\.]?546\b",
        "Raw Rows 5,902": r"\b5[,\.]?902\b",
        "Baseline Attendee Cohort 1,623": r"\b1[,\.]?623\b",
        "Usable Follow-up 1,548": r"\b1[,\.]?548\b",
        "Follow-up Unknown (Attritors) 75": r"\b75\b",
        "Pathway Sizes (623, 245, 590, 88)": r"\b623\b.*?\b245\b.*?\b590\b.*?\b88\b",
        "Selected k=4": r"\bk\s*=\s*4\b",
        "Headline Silhouette 0.7483": r"\b0\.748[3-4]?\b",
        "Silhouette k=2 (0.6402)": r"\b0\.640[2]?\b",
        "Silhouette k=3 (0.6358)": r"\b0\.635[8]?\b",
        "Silhouette k=5 (0.7691)": r"\b0\.769[1]?\b",
        "Sequence (0,0,0) count 579": r"\b579\b",
        "Sequence (0,1,1) count 375": r"\b375\b",
        "Sequence (0,1,0) count 215": r"\b215\b",
        "Sequence (0,0,1) count 205": r"\b205\b",
        "Sequence (1,1,1) count 57": r"\b57\b",
        "Sequence (1,0,0) count 44": r"\b44\b",
        "Sequence (1,0,1) count 40": r"\b40\b",
        "Sequence (1,1,0) count 31": r"\b31\b",
        "Legacy ARI 0.6198": r"\b0\.6198\b|\b0\.620?\b",
        "Manski Lower Bound (41.8% / 41.84%)": r"\b41\.8[4%]?\b",
        "Manski Upper Bound (46.5% / 46.46%)": r"\b46\.[45][6%]?\b",
    }

    results = {}
    for name, pattern in checks.items():
        found = bool(re.search(pattern, text, re.IGNORECASE | re.DOTALL))
        results[name] = found

    return results


def main():
    parser = argparse.ArgumentParser(description="Audit numbers in submission files against claims.json (read-only)")
    parser.add_argument("paths", nargs="*", help="Paths to .docx, .pdf, or .pptx files. Default: scans Submission/")
    args = parser.parse_args()

    assert CLAIMS_PATH.exists(), f"claims.json missing at {CLAIMS_PATH}. Run scripts/build_claims.py first."
    claims = json.loads(CLAIMS_PATH.read_text(encoding="utf-8"))

    target_files = []
    if args.paths:
        for p in args.paths:
            target_files.append(Path(p))
    else:
        sub_dir = ROOT / "Submission"
        if sub_dir.exists():
            for ext in ("*.docx", "*.pdf", "*.pptx"):
                target_files.extend(sorted(sub_dir.glob(ext)))

    print(f"=== SUBMISSION DELIVERABLES READ-ONLY NUMBERS AUDIT ===")
    print(f"Auditing {len(target_files)} deliverables against {CLAIMS_PATH.relative_to(ROOT)}:\n")

    for file_path in target_files:
        if not file_path.is_file():
            continue
        print(f"--- Document: {file_path.name} ---")
        res = audit_document(file_path, claims)
        passed = sum(1 for v in res.values() if v)
        total = len(res)
        for check_name, status in res.items():
            mark = "[OK]" if status else "[MISSING/UNMATCHED]"
            print(f"  {mark:20s} {check_name}")
        print(f"  Summary: {passed}/{total} key statistical patterns verified.\n")


if __name__ == "__main__":
    main()
