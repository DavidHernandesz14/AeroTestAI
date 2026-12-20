import json

from pathlib import Path


class CoverageAnalysisError(RuntimeError):
    """Custom exception for coverage analysis errors."""

    pass


def analyze_coverage(report_path):

    report_path = Path(report_path)

    if not report_path.exists():

        raise CoverageAnalysisError(
            "Coverage report was not generated."
        )

    try:

        report = json.loads(
            report_path.read_text(encoding="utf-8")
        )

    except (OSError, json.JSONDecodeError) as error:

        raise CoverageAnalysisError(
            "Unable to read the coverage report."
        ) from error

    files = report.get("files", {})

    target_data = None

    for filename, data in files.items():

        if Path(filename).name == "target_module.py":

            target_data = data

            break

    if target_data is None:

        raise CoverageAnalysisError(
            "Target module coverage data was not found."
        )

    summary = target_data.get("summary", {})

    total_statements = summary.get(
        "num_statements", 0
    )

    covered_statements = summary.get(
        "covered_lines", 0
    )

    missing_statements = summary.get(
        "missing_lines", 0
    )

    coverage_percentage = round(
        summary.get("percent_covered", 0),
        2
    )

    executed_lines = target_data.get(
        "executed_lines", []
    )

    missing_lines = target_data.get(
        "missing_lines", []
    )

    excluded_lines = target_data.get(
        "excluded_lines", []
    )

    if coverage_percentage >= 90:

        classification = "Excellent"

    elif coverage_percentage >= 75:

        classification = "Good"

    elif coverage_percentage >= 50:

        classification = "Moderate"

    else:

        classification = "Low"

    return {
        "coverage_percentage": coverage_percentage,

        "total_statements": total_statements,

        "covered_statements": covered_statements,

        "missing_statements": missing_statements,

        "executed_lines": executed_lines,

        "missing_lines": missing_lines,

        "excluded_lines": excluded_lines,

        "classification": classification
    }