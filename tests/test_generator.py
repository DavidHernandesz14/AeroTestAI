import json
import pytest

from config import (
    MAX_GENERATED_TESTS,
    MAX_TEST_CODE_SIZE
)

from core.test_generator import (
    TestGenerator as Generator,
    TestGenerationError as GenerationError,
    validate_test_code
)


class MockAIClient:

    model = "mock-model"

    def __init__(self, response):

        self.response = response

    def generate(self, *args, **kwargs):

        return self.response


def test_validate_standalone_test():

    code = """
import target_module

def test_example():
    assert True
"""

    result = validate_test_code(code)

    assert result["valid"] is True
    assert result["test_count"] == 1


def test_validate_class_based_test():

    code = """
import target_module

class TestExample:
    def test_example(self):
        assert True
"""

    result = validate_test_code(code)

    assert result["valid"] is True
    assert result["test_count"] == 1

    assert result["test_names"] == [
        "TestExample.test_example"
    ]


def test_invalid_syntax():

    with pytest.raises(GenerationError):

        validate_test_code("def test_broken()")


def test_empty_test_code():

    with pytest.raises(GenerationError):

        validate_test_code("")


def test_no_test_functions():

    with pytest.raises(GenerationError):

        validate_test_code("print('Hello')")


def test_missing_target_import():

    code = """
def test_example():
    assert True
"""

    with pytest.raises(GenerationError):

        validate_test_code(code)


def test_duplicate_test_names():

    code = """
import target_module

def test_example():
    assert True

def test_example():
    assert True
"""

    with pytest.raises(GenerationError):

        validate_test_code(code)


def test_oversized_test_code():

    with pytest.raises(GenerationError):

        validate_test_code(
            "x" * (MAX_TEST_CODE_SIZE + 1)
        )


@pytest.mark.parametrize(
    "count",
    [0, -1, MAX_GENERATED_TESTS + 1]
)
def test_invalid_requested_count(count):

    generator = Generator()

    with pytest.raises(ValueError):

        generator.generate_tests(
            "def example(): return 1",
            count
        )


def test_mock_test_generation():

    code = """
import target_module

def test_example():
    assert target_module.example() == 1
"""

    client = MockAIClient(
        json.dumps({"test_code": code})
    )

    result = Generator(client).generate_tests(
        "def example(): return 1",
        1
    )

    assert result["generated_count"] == 1


def test_automatic_test_limiting():

    code = """
import target_module

def test_one():
    assert True

def test_two():
    assert True

def test_three():
    assert True
"""

    client = MockAIClient(
        json.dumps({"test_code": code})
    )

    result = Generator(client).generate_tests(
        "def example(): return 1",
        2
    )

    assert result["original_count"] == 3
    assert result["generated_count"] == 2


def test_class_based_test_limiting():

    code = """
import target_module

class TestExample:
    def test_one(self):
        assert True

    def test_two(self):
        assert True

    def test_three(self):
        assert True
"""

    client = MockAIClient(
        json.dumps({"test_code": code})
    )

    result = Generator(client).generate_tests(
        "def example(): return 1",
        2
    )

    assert result["generated_count"] == 2


def test_invalid_ai_json():

    client = MockAIClient(
        "This is not JSON"
    )

    with pytest.raises(GenerationError):

        Generator(client).generate_tests(
            "def example(): return 1",
            1
        )