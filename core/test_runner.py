import os
import sys
import json
import time
import subprocess
import tempfile

from pathlib import Path

from core.coverage_analyzer import (
    analyze_coverage,
    CoverageAnalysisError
)


from config import (
    EXAMPLES_DIR,
    TEST_EXECUTION_TIMEOUT
)

from core.test_generator import validate_test_code


TRUSTED_EXAMPLES = {
    "flight_calculator.py",
    "passenger_manager.py",
    "media_validator.py"
}


class TestExecutionError(RuntimeError):
    """Custom exception for test execution errors."""

    pass


class TestRunner:

    def __init__(self):

        self.timeout = TEST_EXECUTION_TIMEOUT

    def run_tests(
        self,
        source_code,
        test_code,
        filename,
        reviewed=False
    ):

        if reviewed is not True:

            raise TestExecutionError(
                "Tests must be reviewed and approved "
                "before execution."
            )

        if filename not in TRUSTED_EXAMPLES:

            raise TestExecutionError(
                "Execution is restricted to trusted "
                "local example programs."
            )

        trusted_source = (
            EXAMPLES_DIR / filename
        ).read_text(encoding="utf-8")

        if source_code != trusted_source:

            raise TestExecutionError(
                "Source code does not match "
                "the trusted local example."
            )

        validate_test_code(test_code)

        start_time = time.perf_counter()

        with tempfile.TemporaryDirectory(
            prefix="aerotest_"
        ) as temporary_directory:

            workspace = Path(temporary_directory)

            source_path = workspace / "target_module.py"

            test_path = workspace / "test_generated.py"

            report_path = workspace / "report.json"
            
            coverage_path = workspace / "coverage.json"

            source_path.write_text(
                source_code,
                encoding="utf-8"
            )

            test_path.write_text(
                test_code,
                encoding="utf-8"
            )

            config_path = workspace / "pytest.ini"

            config_path.write_text(
                "[pytest]\n",
                encoding="utf-8"
            )

            command = [
                sys.executable,
                "-I",
                "-m",
                "pytest",
                "test_generated.py",
                "-v",
                "--tb=short",
                "-c",
                "pytest.ini",
                "-p",
                "no:cacheprovider",
                "-p",
                "pytest_jsonreport.plugin",
                "-p",
                "pytest_cov.plugin",
                "--json-report",
                "--json-report-file=report.json",
                "--cov=target_module",
                "--cov-report=term-missing",
                "--cov-report=json:coverage.json"
            ]

            environment = os.environ.copy()

            environment["PYTEST_DISABLE_PLUGIN_AUTOLOAD"] = "1"

            environment.pop("PYTEST_ADDOPTS", None)

            environment.pop("PYTEST_PLUGINS", None)

            try:

                process = subprocess.run(
                    command,
                    cwd=workspace,
                    env=environment,
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    timeout=self.timeout
                )

            except subprocess.TimeoutExpired as error:

                raise TestExecutionError(
                    f"Test execution exceeded "
                    f"{self.timeout} seconds."
                ) from error

            execution_time = round(
                time.perf_counter() - start_time,
                3
            )

            if not report_path.exists():

                raise TestExecutionError(
                    "Pytest did not produce a JSON report.\n"
                    + process.stdout
                    + "\n"
                    + process.stderr
                )

            try:

                report = json.loads(
                    report_path.read_text(
                        encoding="utf-8"
                    )
                )

            except (OSError, json.JSONDecodeError) as error:

                raise TestExecutionError(
                    "Unable to read the pytest report."
                ) from error

            summary = report.get("summary", {})

            passed = summary.get("passed", 0)

            failed = summary.get("failed", 0)

            skipped = summary.get("skipped", 0)

            errors = summary.get("error", 0)

            total = summary.get("total", 0)


            pass_rate = (
                round(passed / total * 100, 2)
                if total > 0 else 0.0
            )

            coverage_details = None

            coverage_percentage = None

            coverage_error = None

            try:

                coverage_details = analyze_coverage(
                    coverage_path
                )

                coverage_percentage = (
                    coverage_details[
                        "coverage_percentage"
                    ]
                )

            except CoverageAnalysisError as error:

                coverage_error = str(error)

            return {
                "filename": filename,
                "total": total,
                "passed": passed,
                "failed": failed,
                "skipped": skipped,
                "errors": errors,
                "pass_rate": pass_rate,
                "execution_time": execution_time,
                "exit_code": process.returncode,
                "stdout": process.stdout,
                "stderr": process.stderr,
                "tests": report.get("tests", []),
                "raw_report": report,
                "coverage": coverage_percentage,
                "coverage_details": coverage_details,
                "coverage_error": coverage_error
            }