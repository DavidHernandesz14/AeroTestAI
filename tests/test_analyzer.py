import pytest

from core.analyzer import analyze_source
from config import MAX_SOURCE_SIZE


def test_analyze_simple_function():

    source = """
def add(a, b):
    return a + b
"""

    result = analyze_source(source)

    assert result["total_functions"] == 1
    assert result["total_classes"] == 0
    assert result["functions"][0]["name"] == "add"
    assert result["functions"][0]["parameters"] == ["a", "b"]


def test_analyze_class():

    source = """
class Passenger:
    def get_name(self):
        return "Sarah"
"""

    result = analyze_source(source)

    assert result["total_classes"] == 1
    assert result["total_functions"] == 1

    assert result["classes"][0]["name"] == "Passenger"


def test_detect_imports():

    result = analyze_source(
        "import math\nimport json"
    )

    assert result["total_imports"] == 2
    assert "math" in result["imports"]
    assert "json" in result["imports"]


def test_detect_conditionals():

    source = """
def validate(value):
    if value > 0:
        return True
    return False
"""

    result = analyze_source(source)

    assert result["total_conditionals"] == 1
    assert result["total_complexity"] == 2


def test_detect_loops():

    source = """
def example():
    for i in range(10):
        print(i)
"""

    result = analyze_source(source)

    assert result["total_loops"] == 1


def test_reject_empty_source():

    with pytest.raises(ValueError):

        analyze_source("")


def test_reject_invalid_syntax():

    with pytest.raises(ValueError):

        analyze_source("def broken()")


def test_reject_oversized_source():

    with pytest.raises(ValueError):

        analyze_source(
            "x" * (MAX_SOURCE_SIZE + 1)
        )