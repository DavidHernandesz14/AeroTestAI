from pathlib import Path


# ======================================
# Application Configuration
# ======================================

APP_NAME = "AeroTest AI"

APP_VERSION = "1.0.0"

APP_DESCRIPTION = (
    "AI-Assisted Software Testing Platform"
)


# ======================================
# Project Paths
# ======================================

BASE_DIR = Path(__file__).resolve().parent

EXAMPLES_DIR = BASE_DIR / "examples"

REPORTS_DIR = BASE_DIR / "reports"


# ======================================
# Ollama Configuration
# ======================================

OLLAMA_BASE_URL = "http://127.0.0.1:11434"

DEFAULT_MODEL = "qwen2.5-coder:3b"

AI_REQUEST_TIMEOUT = 180

AI_TEMPERATURE = 0.2


# ======================================
# Testing Configuration
# ======================================

TEST_EXECUTION_TIMEOUT = 30

MAX_SOURCE_SIZE = 100_000

MAX_GENERATED_TESTS = 15

MAX_TEST_CODE_SIZE = 100_000


# ======================================
# Initialize Directories
# ======================================

REPORTS_DIR.mkdir(
    parents=True,
    exist_ok=True
)