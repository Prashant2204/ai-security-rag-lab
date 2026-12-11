"""The CI summary publishes outcomes and expected skips without raw report text."""

import runpy
from pathlib import Path


summarize_tests = runpy.run_path(
    str(Path(__file__).resolve().parents[2] / ".github/scripts/offline_summary.py")
)["summarize_tests"]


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
