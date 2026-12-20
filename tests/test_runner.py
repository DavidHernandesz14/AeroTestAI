import pytest
import subprocess

from config import EXAMPLES_DIR

from core.test_runner import (
    TestRunner as Runner,
    TestExecutionError as ExecutionError
)


def get_flight_source():

    return (
        EXAMPLES_DIR / "flight_calculator.py"
    ).read_text(encoding="utf-8")


def test_successful_execution():

    source = get_flight_source()

    tests = """
import target_module

def test_flight_time():
    assert target_module.calculate_flight_time(
        2500, 500
    ) == 300
"""

    result = Runner().run_tests(
        source,
        tests,
        "flight_calculator.py",
        reviewed=True
    )

    assert result["total"] == 1
    assert result["passed"] == 1
    assert result["failed"] == 0
    assert result["pass_rate"] == 100.0
    assert result["exit_code"] == 0

    assert result["coverage"] is not None
    assert 0 < result["coverage"] <= 100


def test_failed_execution():

    source = get_flight_source()

    tests = """
import target_module

def test_incorrect_expectation():
    assert target_module.calculate_flight_time(
        2500, 500
    ) == 999
"""

    result = Runner().run_tests(
        source,
        tests,
        "flight_calculator.py",
        reviewed=True
    )

    assert result["total"] == 1
    assert result["passed"] == 0
    assert result["failed"] == 1
    assert result["exit_code"] == 1
    assert result["coverage"] is not None


def test_reject_unapproved_execution():

    with pytest.raises(ExecutionError):

        Runner().run_tests(
            get_flight_source(),
            "import target_module",
            "flight_calculator.py",
            reviewed=False
        )


def test_reject_untrusted_filename():

    with pytest.raises(ExecutionError):

        Runner().run_tests(
            "def example(): return 1",
            "import target_module",
            "unknown.py",
            reviewed=True
        )


def test_reject_modified_source():

    with pytest.raises(ExecutionError):

        Runner().run_tests(
            "def modified(): return 1",
            "import target_module",
            "flight_calculator.py",
            reviewed=True
        )


def test_execution_timeout(monkeypatch):

    def mock_run(*args, **kwargs):

        raise subprocess.TimeoutExpired(
            cmd=args[0],
            timeout=2
        )

    monkeypatch.setattr(
        subprocess,
        "run",
        mock_run
    )

    tests = """
import target_module

def test_example():
    assert True
"""

    with pytest.raises(ExecutionError):

        Runner().run_tests(
            get_flight_source(),
            tests,
            "flight_calculator.py",
            reviewed=True
        )