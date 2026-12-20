# AeroTest AI

### AI-Assisted Software Testing & Quality Assurance Platform

AeroTest AI is a Python-based software testing platform
designed to automate source code analysis, unit test
generation, test execution, code coverage measurement,
failure investigation, and technical report generation.

The project demonstrates a software quality assurance
workflow using simulated aerospace and in-flight
entertainment software components.

## Features

- Static Python source code analysis using AST
- Local AI integration through Ollama
- Automated pytest generation using Qwen 2.5 Coder
- Standalone and class-based pytest support
- Generated test syntax and structure validation
- Automatic generated test count limiting
- Human review and approval before execution
- Subprocess-based pytest execution
- Execution timeout and exception handling
- Statement coverage analysis
- Uncovered source code identification
- AI-assisted failure investigation
- Markdown and JSON report generation
- Interactive Streamlit dashboard
- 61 automated regression and integration tests
- GitHub Actions continuous integration workflow

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application development |
| Streamlit | Interactive web interface |
| Ollama | Local AI inference |
| Qwen 2.5 Coder 3B | AI-assisted test generation |
| HTTPX | REST API communication |
| Python AST | Static source code analysis |
| Pytest | Automated software testing |
| Pytest-cov | Code coverage measurement |
| Pytest-json-report | Structured execution results |
| GitHub Actions | Continuous integration |
| Git | Version control |

## System Architecture

```mermaid
flowchart TD
    A[Streamlit Dashboard] --> B[Source Code Analyzer]
    B --> C[AI Test Generator]
    C --> D[Ollama and Qwen Model]
    D --> E[Test Validation]
    E --> F[Human Review and Approval]
    F --> G[Pytest Execution Engine]
    G --> H[Code Coverage Analyzer]
    G --> I[Failure Analyzer]
    I --> D
    H --> J[Report Generator]
    I --> J
    J --> A
```

## Application Screenshots

### Dashboard

![Dashboard](screenshots/dashboard.png)

### Static Source Code Analysis

![Source Analysis](screenshots/source_analysis.png)

### AI Test Generation

![AI Generation](screenshots/ai_generation.png)

### Automated Test Execution

![Test Execution](screenshots/test_execution.png)

### Code Coverage Analysis

![Code Coverage](screenshots/code_coverage.png)

### AI-Assisted Failure Analysis

![Failure Analysis](screenshots/failure_analysis.png)

### Report Generation

![Report Generation](screenshots/report_generation.png)

## Aerospace Example Programs

The application includes three simulated aerospace
software components.

| Module | Description |
|---|---|
| flight_calculator.py | Flight time, distance and progress calculations |
| passenger_manager.py | Passenger registration, seating and occupancy management |
| media_validator.py | Entertainment metadata and playback validation |

These programs are educational examples and are not
intended for operational aircraft systems.

## Testing Workflow

1. Select or upload Python source code.
2. Perform static code analysis.
3. Generate AI-assisted pytest tests.
4. Validate and review generated code.
5. Approve reviewed tests.
6. Execute automated tests.
7. Analyze coverage and individual test outcomes.
8. Investigate failures using the local AI model.
9. Export Markdown and JSON reports.

## Bug Detection and Regression Testing

During development, an intentional boundary-condition
defect was introduced into the media playback completion
function.

The original implementation incorrectly used:

```python
return progress > duration
```

A regression test demonstrated that playback was not
considered complete when progress equaled duration.

The corrected implementation uses:

```python
return progress == duration
```

Automated regression tests verify the corrected behavior
and prevent the original defect from being reintroduced.

## Automated Testing

The project contains 61 automated test cases covering:

- Static code analysis
- Mocked AI API responses
- Connection failures and timeouts
- Standalone and class-based test validation
- Automatic test count limiting
- Execution restrictions
- Test execution and coverage measurement
- Failure extraction
- Report generation
- Aerospace example program regression tests

The automated suite can run independently of Ollama.

![Automated Testing](screenshots/automated_testing.png)

## Installation

### Prerequisites

- Python 3.14
- Git
- Ollama

### Clone the Repository

```bash
git clone https://github.com/DavidHernandesz14/AeroTestAI.git
cd AeroTestAI
```

### Create a Virtual Environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### Install Dependencies

```powershell
python -m pip install -r requirements.txt
```

### Download the Local AI Model

```powershell
ollama pull qwen2.5-coder:3b
```

### Start Ollama

```powershell
ollama serve
```

If Ollama is already running in the background,
this step is unnecessary.

### Launch AeroTest AI

In a separate terminal with the virtual environment activated:

```powershell
python -m streamlit run app.py --server.port 8502 --server.address 127.0.0.1
```

Open:

http://127.0.0.1:8502

## Running Automated Tests

```powershell
python -m pytest tests -v
```

### Code Coverage

```powershell
python -m pytest tests --cov=core --cov=examples --cov-report=term-missing
```

### HTML Coverage Report

```powershell
python -m pytest tests --cov=core --cov=examples --cov-report=html
```

## Continuous Integration

GitHub Actions is configured to automatically perform:

- Python environment setup
- Dependency installation
- Dependency validation
- Python syntax validation
- Automated pytest execution
- Code coverage measurement
- XML test report artifact generation

The CI environment does not require the Ollama service.

## Project Structure

```text
AeroTestAI/
├── .github/
│   └── workflows/
│       └── ci.yml
├── core/
│   ├── analyzer.py
│   ├── ai_client.py
│   ├── test_generator.py
│   ├── test_runner.py
│   ├── coverage_analyzer.py
│   ├── failure_analyzer.py
│   └── report_generator.py
├── examples/
│   ├── flight_calculator.py
│   ├── passenger_manager.py
│   └── media_validator.py
├── tests/
│   ├── test_analyzer.py
│   ├── test_ai_client.py
│   ├── test_generator.py
│   ├── test_runner.py
│   ├── test_reports.py
│   └── test_examples.py
├── reports/
├── screenshots/
├── app.py
├── config.py
├── requirements.txt
└── README.md
```

## Limitations and Responsible AI Usage

- AI-generated tests can contain incorrect assertions.
- The local language model may misinterpret software
  defects and test failures.
- All AI-generated tests and debugging recommendations
  require human review.
- Automated execution is restricted to trusted local
  example programs.
- Temporary execution directories and timeouts do not
  provide a security sandbox.
- Statement coverage does not guarantee software
  correctness or complete behavioral testing.
- The automated test suite measures the core application
  and example programs, not the entire Streamlit interface.

## Future Improvements

- Branch coverage analysis
- Additional programming language support
- Test execution history
- Support for alternative local AI models
- Improved structured AI failure analysis
- Isolated container-based test execution
- Expanded Streamlit interface testing

## Author

David Hernandez

Software Engineering Portfolio Project