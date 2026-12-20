import json
import pytest

import core.report_generator as report_module

from core.coverage_analyzer import (
    analyze_coverage,
    CoverageAnalysisError
)

from core.failure_analyzer import (
    extract_failures,
    FailureAnalyzer,
    FailureAnalysisError
)

from core.report_generator import ReportGenerator


def sample_execution():

    return {
        "filename": "flight_calculator.py",
        "total": 2,
        "passed": 1,
        "failed": 1,
        "skipped": 0,
        "errors": 0,
        "pass_rate": 50.0,
        "execution_time": 0.5,
        "exit_code": 1,
        "stdout": "1 passed, 1 failed",
        "stderr": "",
        "tests": [
            {
                "nodeid": "test_valid",
                "outcome": "passed"
            },
            {
                "nodeid": "test_invalid",
                "outcome": "failed",
                "call": {
                    "outcome": "failed",
                    "longrepr": "AssertionError"
                }
            }
        ]
    }


def test_coverage_analysis(tmp_path):

    path = tmp_path / "coverage.json"

    data = {
        "files": {
            "target_module.py": {
                "summary": {
                    "num_statements": 10,
                    "covered_lines": 8,
                    "missing_lines": 2,
                    "percent_covered": 80
                },
                "executed_lines": [
                    1, 2, 3, 4, 5, 6, 7, 8
                ],
                "missing_lines": [9, 10],
                "excluded_lines": []
            }
        }
    }

    path.write_text(
        json.dumps(data),
        encoding="utf-8"
    )

    result = analyze_coverage(path)

    assert result["coverage_percentage"] == 80
    assert result["classification"] == "Good"
    assert result["missing_statements"] == 2


def test_missing_coverage_report(tmp_path):

    with pytest.raises(CoverageAnalysisError):

        analyze_coverage(
            tmp_path / "missing.json"
        )


def test_failure_extraction():

    failures = extract_failures(
        sample_execution()
    )

    assert len(failures) == 1
    assert failures[0]["test_name"] == "test_invalid"
    assert failures[0]["stages"][0]["message"] == (
        "AssertionError"
    )


def test_no_failures():

    result = {
        "tests": [
            {
                "nodeid": "test_success",
                "outcome": "passed"
            }
        ]
    }

    assert extract_failures(result) == []


def test_failure_analysis_without_failures():

    with pytest.raises(FailureAnalysisError):

        FailureAnalyzer().analyze_failures(
            "",
            "",
            {"tests": []}
        )


def test_report_generation():

    bundle = ReportGenerator().generate_report(
        sample_execution()
    )

    data = bundle["data"]

    assert data["source_file"] == "flight_calculator.py"

    assert data["execution_summary"]["total_tests"] == 2

    assert data["execution_summary"]["pass_rate"] == 50

    assert "Failure Details" in bundle["markdown"]


def test_json_report():

    bundle = ReportGenerator().generate_report(
        sample_execution()
    )

    data = json.loads(bundle["json"])

    assert data["execution_summary"]["failed"] == 1
    assert len(data["failures"]) == 1


def test_save_reports(tmp_path, monkeypatch):

    monkeypatch.setattr(
        report_module,
        "REPORTS_DIR",
        tmp_path
    )

    generator = ReportGenerator()

    bundle = generator.generate_report(
        sample_execution()
    )

    paths = generator.save_report(bundle)

    assert (tmp_path / paths["markdown_path"]).exists()
    assert (tmp_path / paths["json_path"]).exists()