import json

from datetime import datetime, timezone
from uuid import uuid4

from config import (
    APP_NAME,
    APP_VERSION,
    REPORTS_DIR
)

from core.failure_analyzer import extract_failures


class ReportGenerationError(RuntimeError):
    """Custom exception for report generation errors."""

    pass


class ReportGenerator:

    def generate_report(
        self,
        execution_result,
        analysis=None
    ):

        if not isinstance(execution_result, dict):

            raise ReportGenerationError(
                "Invalid test execution results."
            )

        if "total" not in execution_result:

            raise ReportGenerationError(
                "No test execution results available."
            )

        timestamp = datetime.now(timezone.utc)

        report_id = (
            timestamp.strftime("%Y%m%d_%H%M%S")
            + "_"
            + uuid4().hex[:8]
        )

        report = {
            "application": APP_NAME,

            "version": APP_VERSION,

            "report_id": report_id,

            "generated_at": timestamp.isoformat(),

            "source_file": execution_result.get(
                "filename", "Unknown"
            ),

            "source_analysis": analysis,

            "execution_summary": {

                "total_tests": execution_result.get(
                    "total", 0
                ),

                "passed": execution_result.get(
                    "passed", 0
                ),

                "failed": execution_result.get(
                    "failed", 0
                ),

                "skipped": execution_result.get(
                    "skipped", 0
                ),

                "errors": execution_result.get(
                    "errors", 0
                ),

                "pass_rate": execution_result.get(
                    "pass_rate", 0
                ),

                "execution_time": execution_result.get(
                    "execution_time", 0
                ),

                "exit_code": execution_result.get(
                    "exit_code"
                )
            },

            "coverage": execution_result.get(
                "coverage_details"
            ),

            "test_results": [
                {
                    "name": test.get("nodeid", ""),
                    "outcome": test.get(
                        "outcome", "unknown"
                    )
                }

                for test in execution_result.get(
                    "tests", []
                )
            ],

            "failures": extract_failures(
                execution_result
            ),

            "ai_failure_analysis": execution_result.get(
                "failure_analysis"
            ),

            "terminal_output": execution_result.get(
                "stdout", ""
            ),

            "error_output": execution_result.get(
                "stderr", ""
            )
        }

        return {
            "report_id": report_id,
            "data": report,
            "json": json.dumps(
                report,
                indent=4,
                ensure_ascii=False
            ),
            "markdown": self.create_markdown(report)
        }

    def create_markdown(self, report):

        summary = report["execution_summary"]

        lines = [
            "# AeroTest AI — Software Test Report",
            "",
            f"**Report ID:** {report['report_id']}",
            f"**Generated:** {report['generated_at']}",
            f"**Version:** {report['version']}",
            f"**Source file:** {report['source_file']}",
            "",
            "## 1. Execution Summary",
            "",
            "| Metric | Result |",
            "|---|---:|",
            f"| Total tests | {summary['total_tests']} |",
            f"| Passed | {summary['passed']} |",
            f"| Failed | {summary['failed']} |",
            f"| Skipped | {summary['skipped']} |",
            f"| Errors | {summary['errors']} |",
            f"| Pass rate | {summary['pass_rate']}% |",
            f"| Execution time | {summary['execution_time']}s |",
            f"| Pytest exit code | {summary['exit_code']} |",
            ""
        ]

        analysis = report["source_analysis"]

        lines.extend([
            "## 2. Source Code Analysis",
            ""
        ])

        if analysis is not None:

            lines.extend([
                f"- Lines of code: {analysis['total_lines']}",
                f"- Functions and methods: {analysis['total_functions']}",
                f"- Classes: {analysis['total_classes']}",
                f"- Total complexity: {analysis['total_complexity']}",
                ""
            ])

        else:

            lines.extend([
                "Source analysis unavailable.",
                ""
            ])

        lines.extend([
            "## 3. Code Coverage",
            ""
        ])

        coverage = report["coverage"]

        if coverage is not None:

            lines.extend([
                f"- Coverage: {coverage['coverage_percentage']}%",
                f"- Classification: {coverage['classification']}",
                f"- Total statements: {coverage['total_statements']}",
                f"- Covered statements: {coverage['covered_statements']}",
                f"- Missing statements: {coverage['missing_statements']}",
                ""
            ])

            if coverage["missing_lines"]:

                missing = ", ".join(
                    str(line)
                    for line in coverage["missing_lines"]
                )

                lines.append(
                    f"**Uncovered line numbers:** {missing}"
                )

            else:

                lines.append(
                    "No uncovered executable statements detected."
                )

        else:

            lines.append(
                "Coverage data unavailable."
            )

        lines.extend([
            "",
            "## 4. Individual Test Results",
            "",
            "| Test | Outcome |",
            "|---|---|"
        ])

        for test in report["test_results"]:

            name = test["name"].replace("|", "\\|")

            lines.append(
                f"| {name} | "
                f"{test['outcome'].upper()} |"
            )

        lines.extend([
            "",
            "## 5. Failure Details",
            ""
        ])

        if report["failures"]:

            for failure in report["failures"]:

                lines.extend([
                    f"### {failure['test_name']}",
                    ""
                ])

                for stage in failure["stages"]:

                    lines.extend([
                        f"**Stage:** {stage['stage']}",
                        "",
                        "```text",
                        stage["message"],
                        "```",
                        ""
                    ])

        else:

            lines.append(
                "No individual failed tests were detected."
            )

        lines.extend([
            "",
            "## 6. AI-Assisted Failure Analysis",
            ""
        ])

        ai_analysis = report["ai_failure_analysis"]

        if ai_analysis is not None:

            lines.extend([
                f"**Model:** {ai_analysis['model']}",
                "",
                ai_analysis["analysis"],
                "",
                "AI-generated recommendations require human review."
            ])

        else:

            lines.append(
                "No AI failure analysis was generated."
            )

        lines.extend([
            "",
            "## 7. Pytest Terminal Output",
            "",
            "```text",
            report["terminal_output"],
            "```",
            "",
            "## 8. Error Output",
            "",
            "```text",
            report["error_output"] or "None",
            "```",
            "",
            "---",
            "Generated by AeroTest AI."
        ])

        return "\n".join(lines)

    def save_report(self, report_bundle):

        REPORTS_DIR.mkdir(
            parents=True,
            exist_ok=True
        )

        report_id = report_bundle["report_id"]

        # Only accept generated report identifiers.
        import re

        if not re.fullmatch(
            r"\d{8}_\d{6}_[a-f0-9]{8}",
            report_id
        ):

            raise ReportGenerationError(
                "Invalid report identifier."
            )

        markdown_path = (
            REPORTS_DIR
            / f"aerotest_report_{report_id}.md"
        )

        json_path = (
            REPORTS_DIR
            / f"aerotest_report_{report_id}.json"
        )

        markdown_path.write_text(
            report_bundle["markdown"],
            encoding="utf-8"
        )

        json_path.write_text(
            report_bundle["json"],
            encoding="utf-8"
        )

        return {
            "markdown_path": str(markdown_path),
            "json_path": str(json_path)
        }