"""The CI summary publishes outcomes and expected skips without raw report text."""

import runpy
import subprocess
import sys
from pathlib import Path

import pytest
from defusedxml import DTDForbidden


SUMMARY_SCRIPT = Path(__file__).resolve().parents[2] / ".github/scripts/offline_summary.py"
summary_script = runpy.run_path(str(SUMMARY_SCRIPT))
summarize_tests = summary_script["summarize_tests"]
read_report = summary_script["read_report"]


def test_summary_counts_failed_and_skipped_cases_without_exposing_report_text(tmp_path, capsys):
    report = tmp_path / "backend.xml"
    report.write_text(
        '<testsuites><testsuite><testcase/><testcase name="private-case">'
        '<failure message="private-detail"/></testcase><testcase><error>private-detail</error>'
        '</testcase><testcase><skipped message="requires disposable PostgreSQL"/></testcase>'
        '<testcase><skipped message="private-skip"/></testcase></testsuite></testsuites>'
    )

    summarize_tests("Backend pytest", "failure", report)

    summary = capsys.readouterr().out
    assert "Failed (1 passed, 1 failed, 1 with errors, 2 skipped)" in summary
    assert "1 skipped — disposable PostgreSQL" in summary
    assert "1 skipped — unclassified" in summary
    assert "private-" not in summary


def test_summary_requires_counts_for_a_passing_test_step(tmp_path, capsys):
    report = tmp_path / "missing.xml"

    assert not summarize_tests("Backend pytest", "success", report)
    assert summarize_tests("Backend pytest", "skipped", report)
    report.write_text("<testsuite><testcase><error/></testcase></testsuite>")
    assert not summarize_tests("Backend pytest", "success", report)

    summary = capsys.readouterr().out
    assert "Skipped. JUnit counts unavailable" in summary
    assert "Report counts do not support the passing step outcome" in summary


@pytest.mark.parametrize("tag", ["testsuite", "testsuites"])
def test_summary_accepts_valid_junit(tag, tmp_path, capsys):
    report = tmp_path / "valid.xml"
    suite = '<testsuite><testcase name="&lt;!DOCTYPE harmless&gt;"/></testsuite>'
    report.write_text(f"<testsuites>{suite}</testsuites>" if tag == "testsuites" else suite)

    assert summarize_tests("Frontend Vitest", "success", report)
    assert "Passed (1 passed, 0 failed, 0 with errors, 0 skipped)" in capsys.readouterr().out


@pytest.mark.parametrize("xml", [
    '<!DOCTYPE testsuite><testsuite><testcase/></testsuite>',
    '<!DOCTYPE testsuite [<!ENTITY name "private-entity">]>'
    '<testsuite><testcase name="&name;"/></testsuite>',
    '<!DOCTYPE testsuite [<!ENTITY text SYSTEM "file:///private-fixture.xml">]>'
    '<testsuite><testcase>&text;</testcase></testsuite>',
    '<!DOCTYPE testsuite SYSTEM "https://example.invalid/private-dtd">'
    '<testsuite><testcase/></testsuite>',
])
def test_summary_rejects_dtds_and_entities(xml, tmp_path, capsys, deny_network):
    report = tmp_path / "unsafe.xml"
    report.write_text(xml)

    with pytest.raises(DTDForbidden):
        read_report(report)
    assert not summarize_tests("Backend pytest", "success", report)
    assert summarize_tests("Backend pytest", "failure", report)
    assert capsys.readouterr().out == (
        "- Backend pytest — Passed. JUnit counts unavailable.\n"
        "- Backend pytest — Failed. JUnit counts unavailable.\n"
    )


@pytest.mark.parametrize("xml", ["<testsuite>", "<private-root/>"])
def test_summary_rejects_invalid_junit(xml, tmp_path, capsys):
    report = tmp_path / "invalid.xml"
    report.write_text(xml)

    assert not summarize_tests("Backend pytest", "success", report)
    assert capsys.readouterr().out == "- Backend pytest — Passed. JUnit counts unavailable.\n"


@pytest.mark.parametrize("frontend_outcome, exit_code", [("skipped", 0), ("success", 1)])
def test_summary_preserves_setup_failure_without_parser(frontend_outcome, exit_code, tmp_path, capsys, monkeypatch):
    monkeypatch.setitem(sys.modules, "defusedxml", None)
    monkeypatch.setitem(sys.modules, "defusedxml.ElementTree", None)
    main = runpy.run_path(str(SUMMARY_SCRIPT))["main"]
    monkeypatch.chdir(SUMMARY_SCRIPT.parents[2])
    monkeypatch.setattr(subprocess, "check_output", lambda *args, **kwargs: "test-revision")
    monkeypatch.setattr(subprocess, "run", lambda *args, **kwargs: subprocess.CompletedProcess(args, 0))
    monkeypatch.setenv("PYTHON_DEPENDENCIES_OUTCOME", "failure")
    monkeypatch.setenv("BACKEND_TESTS_OUTCOME", "skipped")
    monkeypatch.setenv("FRONTEND_TESTS_OUTCOME", frontend_outcome)
    for filename in ("rag-backend.xml", "rag-frontend.xml"):
        (tmp_path / filename).write_text("<testsuite><testcase/></testsuite>")

    assert main(tmp_path) == exit_code
    output = capsys.readouterr().out
    status = "Passed" if frontend_outcome == "success" else "Skipped"
    assert "- Pinned Python install and pip check — Failed." in output
    assert "- Backend pytest — Skipped. JUnit counts unavailable." in output
    assert f"- Frontend Vitest — {status}. JUnit counts unavailable." in output
    assert "### Tracked input SHA-256 digests" in output
    assert "### Coverage limits" in output
