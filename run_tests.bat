@echo off
REM Quick test runner script for Medical AI Assistant (Windows)

setlocal enabledelayedexpansion

echo ============================================================
echo Medical AI Assistant - Test Suite
echo ============================================================
echo.

REM Check if virtual environment is activated
if "%VIRTUAL_ENV%"=="" (
    echo ERROR: Virtual environment not activated
    echo Run: venv\Scripts\activate
    exit /b 1
)

REM Check if pytest is installed
python -m pip show pytest >nul 2>&1
if errorlevel 1 (
    echo Installing test dependencies...
    pip install pytest pytest-asyncio httpx requests
)

echo.
echo Running tests...
echo.

REM Run tests with options
set "PYTEST_ARGS=-v --tb=short"

REM Check for pytest-cov
python -m pip show pytest-cov >nul 2>&1
if not errorlevel 1 (
    echo Running with coverage report...
    set "PYTEST_ARGS=!PYTEST_ARGS! --cov=app --cov-report=term-missing"
)

REM Run pytest
python -m pytest tests/ %PYTEST_ARGS%

REM Summary
echo.
echo ============================================================
echo Test Results Summary
echo ============================================================
echo.
echo To run specific tests:
echo   pytest tests/test_api_health.py -v
echo   pytest tests/test_llm_service.py -v
echo   pytest tests/test_configuration.py -v
echo.
echo For coverage report:
echo   pytest tests/ --cov=app --cov-report=html
echo.
echo View interactive API docs:
echo   http://127.0.0.1:8000/api/docs
echo.
pause
