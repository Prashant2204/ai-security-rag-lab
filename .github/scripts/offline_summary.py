"""Summarize deterministic CI checks without publishing raw test output or fixture data."""

import hashlib
import os
import subprocess
import sys
from collections import Counter
from pathlib import Path
from xml.etree.ElementTree import ParseError


OUTCOMES = {
    "success": "Passed",
    "failure": "Failed",
    "skipped": "Skipped",
    "cancelled": "Cancelled",
}
EXPECTED_ASSETS = {
    "disposable PostgreSQL",
    "pinned local BGE weights",
    "pinned local generation tokenizer",
}
TRACKED_INPUTS = (
    "backend/requirements.txt",
    "backend/requirements-dev.txt",
    ".nvmrc",
    "frontend/package-lock.json",
    "backend/evaluation/retrieval-v1.json",
    "backend/evaluation/phase7-1.json",
    "backend/tests/fixtures/context_requests.json",
)


def read_report(path):
    # Keep the summary available even when CI dependency installation fails.
    from defusedxml.ElementTree import parse

    counts = dict.fromkeys(("passed", "failed", "errors", "skipped"), 0)
    reasons = Counter()
    root = parse(path, forbid_dtd=True, forbid_entities=True, forbid_external=True).getroot()
    if root.tag not in {"testsuite", "testsuites"}:
        raise ValueError("Invalid JUnit root")
    for case in root.iter("testcase"):
        skipped = case.find("skipped")
        if case.find("error") is not None:
            counts["errors"] += 1
        elif case.find("failure") is not None:
            counts["failed"] += 1
        elif skipped is not None:
            counts["skipped"] += 1
            message = skipped.get("message", "")
            assets = message.removeprefix("requires ").split(" and ")
            if message.startswith("requires ") and all(asset in EXPECTED_ASSETS for asset in assets):
                reasons[" and ".join(assets)] += 1
            else:
                reasons["unclassified, see the test step"] += 1
        else:
            counts["passed"] += 1
    return counts, reasons


def summarize_tests(label, outcome, report):
    status = OUTCOMES.get(outcome, "Unavailable")
    try:
        counts, reasons = read_report(report)
    except (ImportError, OSError, ParseError, ValueError):
        print(f"- {label} — {status}. JUnit counts unavailable.")
        return outcome != "success"

    counts_text = (f"{counts['passed']} passed, {counts['failed']} failed, "
                   f"{counts['errors']} with errors, {counts['skipped']} skipped")
    print(f"- {label} — {status} ({counts_text}).")
    for reason, count in sorted(reasons.items()):
        print(f"  - {count} skipped — {reason}.")
    if outcome == "success" and (not counts["passed"] or counts["failed"] or counts["errors"]):
        print("  - Report counts do not support the passing step outcome.")
        return False
    return True


def main(reports):
    revision = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    clean = subprocess.run(["git", "diff", "--quiet", "HEAD", "--"], check=False).returncode == 0
    print("## Offline verification")
    print(f"\nTested checkout `{revision}`.")
    if not clean:
        print("Tracked files differ from HEAD. Evidence is incomplete.")
    print("\nMode — deterministic synthetic fixtures, mocked generation and backend socket denial.")
    print()
    for label, key in (
        ("Python setup", "PYTHON_OUTCOME"),
        ("Pinned Python install and pip check", "PYTHON_DEPENDENCIES_OUTCOME"),
        ("Node setup", "NODE_OUTCOME"),
        ("Locked frontend install", "FRONTEND_DEPENDENCIES_OUTCOME"),
        ("Frontend type check and build", "FRONTEND_BUILD_OUTCOME"),
    ):
        print(f"- {label} — {OUTCOMES.get(os.getenv(key), 'Unavailable')}.")
    backend_complete = summarize_tests(
        "Backend pytest", os.getenv("BACKEND_TESTS_OUTCOME"), reports / "rag-backend.xml"
    )
    frontend_complete = summarize_tests(
        "Frontend Vitest", os.getenv("FRONTEND_TESTS_OUTCOME"), reports / "rag-frontend.xml"
    )

    print("\n### Tracked input SHA-256 digests\n")
    inputs_complete = True
    for filename in TRACKED_INPUTS:
        try:
            digest = hashlib.sha256(Path(filename).read_bytes()).hexdigest()
        except OSError:
            digest = "unavailable"
            inputs_complete = False
        print(f"- `{filename}` — `{digest}`")

    print("\n### Coverage limits\n")
    print("- Real Chrome smoke, disposable PostgreSQL, pinned model and tokenizer, and private corpus replay run locally.")
    print("- Live inference, live answer quality, and independent Judge adjudication are outside this gate.")
    print("- Frozen Judge calibration findings remain open. See `docs/EVALUATION.md` for local methods and historical results.")
    return 0 if all((clean, backend_complete, frontend_complete, inputs_complete)) else 1


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1])))
