import httpx

from config import (
    OLLAMA_BASE_URL,
    DEFAULT_MODEL,
    AI_REQUEST_TIMEOUT,
    AI_TEMPERATURE
)


class AIClientError(RuntimeError):
    """Custom exception for AI communication errors."""

    pass


class OllamaClient:

    def __init__(self, model=DEFAULT_MODEL):

        self.base_url = OLLAMA_BASE_URL

        self.model = model

        self.timeout = AI_REQUEST_TIMEOUT

    def _request(self, method, endpoint, **kwargs):
        """Send an HTTP request to the Ollama API."""

        try:

            response = httpx.request(
                method,
                f"{self.base_url}{endpoint}",
                **kwargs
            )

            response.raise_for_status()

            data = response.json()

            if not isinstance(data, dict):

                raise AIClientError(
                    "Unexpected response from Ollama."
                )

            return data

        except httpx.TimeoutException as error:

            raise AIClientError(
                "Ollama request timed out."
            ) from error

        except httpx.ConnectError as error:

            raise AIClientError(
                "Cannot connect to Ollama. "
                "Make sure Ollama is running."
            ) from error

        except httpx.HTTPStatusError as error:

            raise AIClientError(
                f"Ollama returned HTTP "
                f"{error.response.status_code}."
            ) from error

        except httpx.RequestError as error:

            raise AIClientError(
                f"Network request failed: {error}"
            ) from error

        except ValueError as error:

            raise AIClientError(
                "Ollama returned invalid JSON."
            ) from error

    def list_models(self):
        """Return available local AI models."""

        data = self._request(
            "GET",
            "/api/tags",
            timeout=5.0
        )

        return [
            model["name"]
            for model in data.get("models", [])
            if isinstance(model, dict)
            and isinstance(model.get("name"), str)
        ]

    def check_connection(self):
        """Check server connectivity and model availability."""

        try:

            models = self.list_models()

            return {
                "connected": True,
                "model_available": self.model in models,
                "selected_model": self.model,
                "available_models": models,
                "error": None
            }

        except AIClientError as error:

            return {
                "connected": False,
                "model_available": False,
                "selected_model": self.model,
                "available_models": [],
                "error": str(error)
            }

    def generate(self, prompt, system_prompt=None,
                 json_mode=False):
        """Generate a response using the local AI model."""

        if not isinstance(prompt, str) or not prompt.strip():

            raise ValueError(
                "AI prompt cannot be empty."
            )

        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": AI_TEMPERATURE
            }
        }

        if system_prompt:

            payload["system"] = system_prompt

        if json_mode:

            payload["format"] = "json"

        data = self._request(
            "POST",
            "/api/generate",
            json=payload,
            timeout=self.timeout
        )

        result = data.get("response")

        if not isinstance(result, str) or not result.strip():

            raise AIClientError(
                "Ollama returned an empty response."
            )

        return result.strip()