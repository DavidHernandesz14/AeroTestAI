import pytest
import httpx

from config import DEFAULT_MODEL

from core.ai_client import (
    OllamaClient,
    AIClientError
)


def test_list_models(monkeypatch):

    def mock_request(*args, **kwargs):

        return httpx.Response(
            200,
            json={
                "models": [
                    {"name": DEFAULT_MODEL}
                ]
            },
            request=httpx.Request(
                "GET",
                "http://127.0.0.1:11434/api/tags"
            )
        )

    monkeypatch.setattr(
        httpx,
        "request",
        mock_request
    )

    models = OllamaClient().list_models()

    assert DEFAULT_MODEL in models


def test_successful_connection(monkeypatch):

    monkeypatch.setattr(
        OllamaClient,
        "list_models",
        lambda self: [DEFAULT_MODEL]
    )

    result = OllamaClient().check_connection()

    assert result["connected"] is True
    assert result["model_available"] is True


def test_missing_model(monkeypatch):

    monkeypatch.setattr(
        OllamaClient,
        "list_models",
        lambda self: []
    )

    result = OllamaClient().check_connection()

    assert result["connected"] is True
    assert result["model_available"] is False


def test_connection_failure(monkeypatch):

    def mock_request(*args, **kwargs):

        raise httpx.ConnectError(
            "Connection refused"
        )

    monkeypatch.setattr(
        httpx,
        "request",
        mock_request
    )

    result = OllamaClient().check_connection()

    assert result["connected"] is False
    assert result["error"] is not None


def test_generate_response(monkeypatch):

    def mock_request(*args, **kwargs):

        return httpx.Response(
            200,
            json={
                "response": "Mock AI response"
            },
            request=httpx.Request(
                "POST",
                "http://127.0.0.1:11434/api/generate"
            )
        )

    monkeypatch.setattr(
        httpx,
        "request",
        mock_request
    )

    response = OllamaClient().generate(
        "Generate a test"
    )

    assert response == "Mock AI response"


def test_empty_prompt():

    with pytest.raises(ValueError):

        OllamaClient().generate("")


def test_request_timeout(monkeypatch):

    def mock_request(*args, **kwargs):

        raise httpx.ReadTimeout(
            "Request timed out"
        )

    monkeypatch.setattr(
        httpx,
        "request",
        mock_request
    )

    with pytest.raises(AIClientError):

        OllamaClient().generate("Test prompt")