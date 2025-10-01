# RESTful API Pytest Automation

Automated API testing framework for [restful-api.dev](https://restful-api.dev/), built with Python and Pytest.

[![Test Execution](https://github.com/NayeemJohnY/restful-api-pytest-automation/actions/workflows/test-execution.yml/badge.svg)](https://github.com/NayeemJohnY/restful-api-pytest-automation/actions/workflows/test-execution.yml)

> **Note:** The test workflow is deliberately written to fail, to demonstrate failure reporting and CI/CD integration.

:link: **[Test_Reports_In_Github_Pages](https://nayeemjohny.github.io/restful-api-pytest-automation/)**

## Introduction

This repository provides an automated test suite for the public [restful-api.dev](https://restful-api.dev/) service. The API supports standard REST operations (GET, POST, PUT, PATCH, DELETE) for object management and is designed for learning and testing API automation.

**Key features of the API:**
- Supports CRUD operations on objects (GET, POST, PUT, PATCH, DELETE)
- Accepts flexible schemas for POST/PUT/PATCH
- Returns standard HTTP status codes (with some deviations, e.g., POST returns 200 OK instead of 201)
- No authentication required
- Useful for learning, practicing, and demonstrating API automation

## Key Features of This Project

- **Pytest-based**: Modular, scalable, and easy-to-extend test suite using Pytest
- **Custom API client**: Wrapper around `requests` for base URL handling and logging
- **Reusable fixtures**: For API client and test data setup
- **Comprehensive assertions**: With logging for traceability
- **Test design coverage**: Includes positive and negative test cases for all major API endpoints
- **Easy local setup**: Simple requirements and virtual environment support

## Project Structure

```
restful-api-pytest-automation/
│
├── helpers/
│   ├── api_client.py                   # Custom API client for HTTP requests
│   └── validator.py                    # Assertion helpers with logging
│
├── tests/
│   ├── test_create_object.py           # POST object tests
│   ├── test_delete_object.py           # DELETE object tests
│   ├── test_get_object.py              # GET object tests
│   ├── test_update_object.py           # PUT/PATCH object tests
│   └── base_test.py                    # Base test class and shared logic
│
├── conftest.py                         # Pytest fixtures and configuration
├── requirements.txt                    # Python dependencies
├── pytest.ini                          # Pytest configuration
├── README.md                           # Project documentation
├── TestDesignAndObservations.md        # Test design and exploratory notes
└── ...
```

## Local Environment Setup

Follow these steps to set up your local development environment:

1. **Create a virtual environment:**
    ```bash
    python -m venv .venv
    ```

2. **Activate the virtual environment:**
    - On Windows Git Bash/Linux:
      ```bash
      .venv/Scripts/activate
      ```
    - On macOS:
      ```bash
      source .venv/bin/activate
      ```

3. **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

4. **Upgrade dependencies:**
    ```bash
    pip install -r requirements.txt --upgrade
    ```

## Pytest Configuration and Execution

This project uses [pytest](https://docs.pytest.org/) as the testing framework with comprehensive configuration options for flexible test execution.

### Test Selection and Filtering

```bash
# Run specific test file
pytest tests/test_create_object.py

# Run specific test class
pytest tests/test_create_object.py::TestCreateObject

# Run specific test method
pytest tests/test_create_object.py::TestCreateObject::test_should_create_valid_object

# Run tests from multiple files
pytest tests/test_create_object.py tests/test_get_object.py
```

### Pytest Markers

This project uses [pytest markers](https://docs.pytest.org/en/stable/example/markers.html) to organize and selectively run tests:

- `@pytest.mark.smoke`: Quick smoke tests for core functionality
- `@pytest.mark.negative`: Error handling and negative scenario tests

You can run tests with a specific marker using the `-m` option:

```bash
pytest -m smoke
pytest -m negative
pytest -m "smoke or negative"
pytest -m "not smoke"  # Exclude smoke tests
```

### Running Tests by Keyword (-k option)

You can run tests that match a specific keyword or substring in the test name using the `-k` option:

```bash
# Run all tests containing "create" in the name
pytest -k create

# Run tests that match both keywords
pytest -k "create and object"

# Run tests that match either keyword
pytest -k "create or delete"

# Run tests that don't contain a keyword
pytest -k "not delete"
```

### Parallel Test Execution

This project supports parallel test execution using [pytest-xdist](https://pypi.org/project/pytest-xdist/) for faster test runs:

```bash
# Run tests in parallel using 4 worker processes
pytest -n 4

# Run tests in parallel with auto-detection of CPU cores
pytest -n auto

# Run specific tests in parallel
pytest -n 4 -k "create or update"

# Run tests in parallel with markers
pytest -n 4 -m "smoke or negative"
```

### Pytest Configuration File

The project includes a `pytest.ini` configuration file with the following settings:

```ini
[tool:pytest]
testpaths = tests
addopts = -v --tb=short
markers =
    smoke: Quick smoke tests
    negative: Error handling tests
```

### Integration with CI/CD

The GitHub Actions workflow supports all pytest options through manual dispatch parameters:

- **test_name**: Filter by test name or keyword
- **test_group**: Filter by marker
- **parallel_workers**: Enable parallel execution for faster CI/CD runs
- **publish_report**: Control report publishing

**Benefits in CI/CD:**
- **Faster feedback**: Parallel execution reduces test runtime
- **Better resource utilization**: Efficient use of GitHub Actions runners
- **Scalable testing**: Handle large test suites with multiple workers
- **Flexible execution**: Run targeted tests or full suites as needed

Example workflow dispatch with parallel execution:
```yaml
- name: Execute Test
  run: |
    pytest -n 4 -m "${{ inputs.test_group }}" -k "${{ inputs.test_name }}"
```

## CI/CD Integration

This project includes GitHub Actions workflow for automated testing and CI/CD demonstration:

### Workflow Features

- **Automated Testing**: Runs the full test suite on every push and pull request
- **HTML Report Generation**: Generates detailed HTML test reports using pytest-html
- **Allure Report Generation**: Creates beautiful, interactive test reports with Allure Framework
- **GitHub Pages Publishing**: Automatically publishes test reports to GitHub Pages
- **Manual Test Execution**: Support for running specific tests via workflow dispatch

### Workflow Configuration

The workflow `.github/workflows/test-execution.yml` includes:
- Python environment setup with containerized execution
- Dependency installation and environment preparation
- Test execution with detailed logging and customizable parameters
- HTML report generation using pytest-html
- Allure report generation with historical data
- Artifact upload for test results
- Automatic publishing to GitHub Pages

### Test Reports

#### Pytest HTML Reports
- Generated using `pytest-html` plugin
- Detailed test execution results with screenshots and logs
- Accessible at: `[https://[username].github.io/[repo]/pytest-html/report.html](https://nayeemjohny.github.io/restful-api-pytest-automation/)`

#### Allure Reports
- Interactive and visually appealing test reports
- Historical test execution data and trends
- Step-by-step test execution details
- Test categorization and filtering capabilities
- Accessible at: `[https://[username].github.io/[repo]/allure-report/](https://nayeemjohny.github.io/restful-api-pytest-automation/)`

### Workflow Triggers

The GitHub Actions workflow is triggered by:
- **Push events**: Runs on every push to the `main` branch (only when Python files change)
- **Pull request events**: Runs when PRs are opened, synchronized, or reopened targeting the `main` branch
- **Manual dispatch**: Can be triggered manually from the Actions tab with custom parameters

### Manual Test Execution

You can manually trigger the workflow with specific parameters:

- **test_name**: Run specific test file/class/function (e.g., `test_create_object` or `test_should_create_valid_object`)
- **test_group**: Run tests by marker (e.g., `smoke`, `negative`, or `"smoke or negative"`)
- **publish_report**: Choose whether to publish reports to GitHub Pages (default: true)

### Using workflow_call from Another Repository

This workflow can be called from other repositories using `workflow_call`. Add this to another repository's workflow file:

```yaml
name: Restful API Build

on:
  workflow_dispatch:
  push:
    branches: [ main ]

jobs:
  build:
    ... # Build code
  deploy:
    needs: [build]
    ... # Deploy code
  test-api:
    needs: [deploy]
    uses: NayeemJohnY/restful-api-pytest-automation/.github/workflows/test-execution.yml@main
    with:
      publish_report: true
      parallel: true
```
