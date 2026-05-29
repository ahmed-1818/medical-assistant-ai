#!/bin/bash
# Quick test runner script for Medical AI Assistant

set -e  # Exit on error

echo "============================================================"
echo "Medical AI Assistant - Test Suite"
echo "============================================================"

# Check if virtual environment is activated
if [[ -z "$VIRTUAL_ENV" ]]; then
    echo "ERROR: Virtual environment not activated"
    echo "Run: source venv/Scripts/activate"
    exit 1
fi

# Check if pytest is installed
if ! command -v pytest &> /dev/null; then
    echo "Installing test dependencies..."
    pip install pytest pytest-asyncio httpx requests
fi

echo ""
echo "Running tests..."
echo ""

# Run tests with options
PYTEST_ARGS="-v --tb=short"

# Add coverage if available
if pip show pytest-cov &> /dev/null; then
    echo "Running with coverage report..."
    PYTEST_ARGS="$PYTEST_ARGS --cov=app --cov-report=term-missing"
fi

# Run pytest
python -m pytest tests/ $PYTEST_ARGS

# Summary
echo ""
echo "============================================================"
echo "Test Results Summary"
echo "============================================================"
echo ""
echo "To run specific tests:"
echo "  pytest tests/test_api_health.py -v"
echo "  pytest tests/test_llm_service.py -v"
echo "  pytest tests/test_configuration.py -v"
echo ""
echo "For coverage report:"
echo "  pytest tests/ --cov=app --cov-report=html"
echo ""
echo "View interactive API docs:"
echo "  http://127.0.0.1:8000/api/docs"
echo ""
