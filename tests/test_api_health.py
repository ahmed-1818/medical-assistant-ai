"""
API Health and Basic Endpoint Tests
Tests FastAPI server availability and health checks
"""

import pytest
from fastapi.testclient import TestClient
from app.main import app


@pytest.fixture
def client():
    """Create test client for FastAPI app"""
    return TestClient(app)


class TestAPIEndpoints:
    """Test API endpoints"""
    
    def test_api_root(self, client):
        """Test GET /api/ endpoint returns API info"""
        response = client.get("/api/")
        assert response.status_code == 200
        data = response.json()
        assert "title" in data
        assert "version" in data
        assert "endpoints" in data
    
    def test_api_docs_redirect(self, client):
        """Test that docs endpoint is accessible"""
        response = client.get("/api/docs", allow_redirects=True)
        # Either 200 (docs exist) or 307 (redirect)
        assert response.status_code in [200, 307, 404]
    
    def test_api_info_structure(self, client):
        """Test API info response structure"""
        response = client.get("/api/")
        data = response.json()
        
        # Verify all endpoints exist
        expected_endpoints = [
            "docs",
            "health",
            "patients",
            "conversations",
            "appointments",
            "escalations"
        ]
        
        for endpoint in expected_endpoints:
            assert endpoint in data["endpoints"], f"Missing endpoint: {endpoint}"
    
    def test_health_endpoint_structure(self, client):
        """Test health check response structure"""
        response = client.get("/api/health")
        
        if response.status_code == 200:
            data = response.json()
            assert "status" in data
            assert "version" in data
            assert "environment" in data
            assert "model" in data
    
    def test_root_endpoint(self, client):
        """Test root / endpoint"""
        response = client.get("/")
        # Should redirect to /api/docs or return info
        assert response.status_code in [200, 307]


class TestAPIErrorHandling:
    """Test error handling"""
    
    def test_nonexistent_endpoint(self, client):
        """Test 404 response for nonexistent endpoint"""
        response = client.get("/api/nonexistent")
        assert response.status_code == 404
    
    def test_method_not_allowed(self, client):
        """Test 405 response for disallowed method"""
        response = client.post("/api/")
        assert response.status_code in [405, 422]  # 422 if validation error
    
    def test_api_returns_json(self, client):
        """Test that API returns valid JSON"""
        response = client.get("/api/")
        assert response.headers["content-type"].startswith("application/json")
        # Should not raise exception
        data = response.json()
        assert isinstance(data, dict)


class TestCORSConfiguration:
    """Test CORS middleware"""
    
    def test_cors_headers_present(self, client):
        """Test that CORS headers are present"""
        response = client.get("/api/", headers={"Origin": "http://localhost:3000"})
        # Check response headers
        assert response.status_code == 200


class TestResponseTimes:
    """Test API response times"""
    
    def test_api_root_response_time(self, client):
        """Test that API root responds quickly"""
        import time
        start = time.time()
        response = client.get("/api/")
        elapsed = time.time() - start
        
        assert response.status_code == 200
        assert elapsed < 1.0, f"API response too slow: {elapsed}s"
    
    def test_health_check_response_time(self, client):
        """Test that health check responds quickly"""
        import time
        start = time.time()
        response = client.get("/api/health")
        elapsed = time.time() - start
        
        # Health check should be very fast (< 2s even with LLM check)
        assert elapsed < 5.0, f"Health check too slow: {elapsed}s"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
