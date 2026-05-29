# Testing Guide - Medical AI Assistant

Comprehensive testing strategy for the Medical AI Patient Recovery System.

## Table of Contents
1. [Quick Start](#quick-start)
2. [Manual Testing](#manual-testing)
3. [Automated Testing](#automated-testing)
4. [Test Coverage](#test-coverage)
5. [Performance Testing](#performance-testing)
6. [CI/CD Integration](#cicd-integration)

---

## Quick Start

### Install Testing Dependencies

```bash
# In your activated virtual environment
pip install pytest pytest-asyncio httpx requests
```

### Run All Tests

```bash
# From project root
pytest tests/ -v
```

### Run Specific Test Categories

```bash
# Unit tests only
pytest tests/ -v -m unit

# Integration tests
pytest tests/ -v -m integration

# Skip slow tests
pytest tests/ -v -m "not slow"

# Test with coverage report
pytest tests/ --cov=app --cov-report=html
```

---

## Manual Testing

### 1. API Documentation

**Open browser and visit:**
```
http://127.0.0.1:8000/api/docs
```

This opens **Swagger UI** - interactive API documentation where you can:
- See all available endpoints
- View request/response schemas
- Test endpoints directly with "Try it out" button

---

### 2. Health Check

**Using curl:**
```bash
curl http://127.0.0.1:8000/api/health
```

**Expected Response:**
```json
{
  "status": "healthy",
  "version": "v1",
  "environment": "development",
  "model": "mixtral-8x7b-32768"
}
```

---

### 3. API Information

**Using curl:**
```bash
curl http://127.0.0.1:8000/api/
```

**Expected Response:**
```json
{
  "title": "Medical AI Assistant API",
  "version": "v1",
  "description": "1.0.0",
  "endpoints": {
    "docs": "/api/docs",
    "health": "/api/health",
    "patients": "/api/patients",
    "conversations": "/api/conversations",
    "appointments": "/api/appointments",
    "escalations": "/api/escalations"
  }
}
```

---

### 4. Test Emergency Detection

**Using Python:**
```python
import asyncio
from app.services.llm_service import GroqLLMService

async def test_emergency():
    service = GroqLLMService()
    
    # Test case 1: Emergency keyword
    result1 = service.detect_emergency("I have severe chest pain")
    print(f"Severe pain detected: {result1}")  # Should be True
    
    # Test case 2: Normal message
    result2 = service.detect_emergency("I need to schedule an appointment")
    print(f"Normal message: {result2}")  # Should be False
    
    # Test case 3: LLM response
    response = await service.generate_response("Hello, I'm here for my follow-up")
    print(f"LLM Response: {response[:100]}...")

# Run test
asyncio.run(test_emergency())
```

---

### 5. Postman Collection

**Create a Postman collection with these requests:**

#### Request 1: API Info
```
GET http://127.0.0.1:8000/api/
```

#### Request 2: Health Check
```
GET http://127.0.0.1:8000/api/health
```

#### Request 3: Test LLM Response (When endpoints available)
```
POST http://127.0.0.1:8000/api/conversations
Body (JSON):
{
  "patient_id": "P001",
  "message": "I'm having pain in my recovery"
}
```

---

## Automated Testing

### Test Structure

```
tests/
├── __init__.py
├── conftest.py                 # Shared fixtures and config
├── test_llm_service.py        # LLM service unit tests
├── test_api_health.py         # API endpoint tests
├── test_configuration.py      # Config validation tests
├── integration/               # Integration tests (future)
└── e2e/                       # End-to-end tests (future)
```

### Run Tests

```bash
# Run all tests with verbose output
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=app --cov-report=html

# Run specific test file
pytest tests/test_api_health.py -v

# Run specific test
pytest tests/test_llm_service.py::TestGroqLLMService::test_detect_emergency_false -v

# Run with live output (no capture)
pytest tests/ -v -s

# Run tests in parallel (install pytest-xdist first)
pytest tests/ -v -n auto
```

### Test Files Overview

#### `test_llm_service.py`
- Tests Groq LLM service initialization
- Emergency detection logic
- Response generation (with Groq API)
- Appointment extraction
- Patient profile generation

**Key Tests:**
```bash
pytest tests/test_llm_service.py::TestGroqLLMService::test_detect_emergency_with_keywords -v
pytest tests/test_llm_service.py::TestEmergencyDetection -v
```

#### `test_api_health.py`
- API endpoint availability
- Response status codes
- Response time checks
- JSON structure validation
- Error handling
- CORS configuration

**Key Tests:**
```bash
pytest tests/test_api_health.py::TestAPIEndpoints::test_api_root -v
pytest tests/test_api_health.py::TestResponseTimes -v
```

#### `test_configuration.py`
- Settings loading from `.env`
- Required configuration validation
- Type checking
- Range validation

**Key Tests:**
```bash
pytest tests/test_configuration.py::TestConfigurationLoading -v
```

---

## Test Coverage

### Generate Coverage Report

```bash
# HTML coverage report
pytest tests/ --cov=app --cov-report=html

# View report
open htmlcov/index.html  # macOS
start htmlcov/index.html  # Windows
# Or navigate to htmlcov/index.html in browser
```

### Coverage Goals

| Component | Target | Status |
|-----------|--------|--------|
| LLM Service | 85% | In Progress |
| Config | 90% | ✅ |
| API Endpoints | 80% | In Progress |
| Constants | 100% | ✅ |

---

## Performance Testing

### 1. Response Time Test

```bash
# Test API response times
pytest tests/test_api_health.py::TestResponseTimes -v
```

### 2. Load Testing with Apache Bench

```bash
# Install Apache Bench (Windows/macOS via Homebrew)
brew install httpd  # macOS
# Or download ab.exe from Apache Lounge for Windows

# Test 100 concurrent requests
ab -n 1000 -c 100 http://127.0.0.1:8000/api/health

# Expected metrics:
# - Requests per second > 100
# - Mean response time < 100ms
# - Failed requests = 0
```

### 3. Load Testing with Locust

```bash
# Install locust
pip install locust

# Create locustfile.py (see example below)
# Run tests
locust -f locustfile.py --host=http://127.0.0.1:8000
```

**Example locustfile.py:**
```python
from locust import HttpUser, task, between

class APIUser(HttpUser):
    wait_time = between(1, 3)
    
    @task(3)
    def api_info(self):
        self.client.get("/api/")
    
    @task(1)
    def health_check(self):
        self.client.get("/api/health")
```

---

## Workflow Testing

### Test Complete Patient Interaction Flow

```python
# workflow_test.py
import asyncio
from app.services.llm_service import GroqLLMService
from app.core.constants import PatientStatus

async def test_complete_workflow():
    """Test complete patient recovery workflow"""
    llm = GroqLLMService()
    
    print("=" * 60)
    print("Testing Complete Patient Workflow")
    print("=" * 60)
    
    # Step 1: Initial consultation
    print("\n[Step 1] Initial Consultation")
    initial_response = await llm.generate_response(
        "I just had surgery 3 days ago and I'm experiencing some pain"
    )
    print(f"Response: {initial_response[:150]}...")
    
    # Step 2: Emergency detection
    print("\n[Step 2] Emergency Detection")
    emergency_check = llm.detect_emergency(
        "I suddenly feel severe chest pain and can't breathe"
    )
    print(f"Emergency Detected: {emergency_check}")
    
    # Step 3: Appointment extraction
    print("\n[Step 3] Appointment Extraction")
    apt_info = await llm.extract_appointment_info(
        "I want to schedule a follow-up for next Wednesday at 2 PM"
    )
    print(f"Appointment Info: {apt_info[:100]}...")
    
    # Step 4: Profile update
    print("\n[Step 4] Patient Profile Update")
    conversation = [
        {"role": "patient", "content": "I had ACL surgery last week"},
        {"role": "assistant", "content": "How is your recovery progressing?"},
        {"role": "patient", "content": "I'm on pain medication and doing PT"}
    ]
    profile = await llm.generate_patient_profile_update(conversation)
    print(f"Profile: {profile[:100]}...")
    
    print("\n" + "=" * 60)
    print("Workflow test completed successfully!")
    print("=" * 60)

if __name__ == "__main__":
    asyncio.run(test_complete_workflow())
```

**Run it:**
```bash
python workflow_test.py
```

---

## Error Scenario Testing

### Test 1: Invalid API Key

**Modify `.env` temporarily:**
```bash
GROQ_API_KEY=invalid_key_test
```

**Expected Behavior:**
```bash
curl http://127.0.0.1:8000/api/health
# Should return error message about API key
```

### Test 2: Offline API

**Stop API server:**
```bash
Ctrl + C
```

**Try to connect:**
```bash
curl http://127.0.0.1:8000/api/
# Should fail with "Connection refused"
```

### Test 3: Malformed Requests

```bash
# Missing required header
curl -X POST http://127.0.0.1:8000/api/ -d "invalid json"

# Expected: 400 Bad Request or 422 Unprocessable Entity
```

---

## CI/CD Integration

### GitHub Actions Example

**Create `.github/workflows/tests.yml`:**
```yaml
name: Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v2
    
    - name: Set up Python
      uses: actions/setup-python@v2
      with:
        python-version: '3.11'
    
    - name: Install dependencies
      run: |
        python -m pip install --upgrade pip
        pip install -r requirements.txt
        pip install pytest pytest-asyncio pytest-cov
    
    - name: Run tests
      run: pytest tests/ --cov=app --cov-report=xml
    
    - name: Upload coverage
      uses: codecov/codecov-action@v2
```

---

## Testing Checklist

Before deploying, verify:

- [ ] All unit tests pass: `pytest tests/ -v`
- [ ] No API errors on `/api/` endpoint
- [ ] Health check returns healthy status
- [ ] Emergency detection works (with test keywords)
- [ ] LLM responses generated successfully
- [ ] Configuration loaded from `.env`
- [ ] CORS headers present
- [ ] Response times < 1 second
- [ ] No console errors in server logs
- [ ] Database connection working (when available)

---

## Troubleshooting Tests

### Issue: "ModuleNotFoundError: No module named 'app'"

**Solution:**
```bash
# Run from project root
cd /path/to/medical-ai-assistant-master
pytest tests/ -v
```

### Issue: "AsyncioDeprecationWarning"

**Solution:**
```bash
# Use pytest-asyncio plugin
pip install pytest-asyncio
```

### Issue: "GROQ_API_KEY not set"

**Solution:**
```bash
# Tests should handle missing API key gracefully
# Use pytest.skip() for tests requiring API
```

### Issue: Port 8000 already in use

**Solution:**
```bash
# Kill process using port 8000
# On Windows:
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# On macOS/Linux:
lsof -ti:8000 | xargs kill -9
```

---

## Test Reporting

### Generate Test Report

```bash
# JSON report
pytest tests/ --json-report --json-report-file=report.json

# HTML report
pytest tests/ --html=report.html --self-contained-html

# JUnit XML (for CI/CD)
pytest tests/ --junit-xml=test-results.xml
```

---

## Next Steps

1. **Run Manual Tests** - Verify server is responding
2. **Run Automated Tests** - Confirm all tests pass
3. **Check Coverage** - Aim for 80%+ coverage
4. **Performance Test** - Validate response times
5. **Document Results** - Save test report

For more advanced testing (DB integration, auth, etc.), see Task 3 documentation.
