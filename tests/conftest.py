"""
Pytest configuration and fixtures
"""

import pytest
import os
import asyncio
from pathlib import Path


# Set test environment
os.environ["ENVIRONMENT"] = "testing"
os.environ["DEBUG"] = "True"


@pytest.fixture(scope="session")
def event_loop():
    """Create event loop for async tests"""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
def test_data_dir():
    """Get test data directory"""
    return Path(__file__).parent / "data"


# Markers for test categorization
def pytest_configure(config):
    """Register custom markers"""
    config.addinivalue_line(
        "markers", "unit: Unit tests (fast, isolated)"
    )
    config.addinivalue_line(
        "markers", "integration: Integration tests (may need external services)"
    )
    config.addinivalue_line(
        "markers", "e2e: End-to-end tests (full workflow)"
    )
    config.addinivalue_line(
        "markers", "slow: Slow tests (skip with -m 'not slow')"
    )
    config.addinivalue_line(
        "markers", "requires_api: Tests requiring external API"
    )
