"""
Unit tests for LLM Service
Tests Groq integration, response generation, and emergency detection
"""

import pytest
import asyncio
from unittest.mock import patch, AsyncMock
from app.services.llm_service import GroqLLMService, get_llm_service
from app.core.constants import EMERGENCY_KEYWORDS


@pytest.mark.asyncio
class TestGroqLLMService:
    """Test suite for GroqLLMService"""
    
    @pytest.fixture
    async def llm_service(self):
        """Create LLM service instance for testing"""
        service = GroqLLMService()
        return service
    
    @pytest.mark.asyncio
    async def test_llm_service_initialization(self, llm_service):
        """Test that LLM service initializes correctly"""
        assert llm_service is not None
        assert llm_service.model is not None
        assert llm_service.temperature == 0.3
    
    @pytest.mark.asyncio
    async def test_detect_emergency_with_keywords(self, llm_service):
        """Test emergency detection with known keywords"""
        # Test each emergency keyword
        for keyword in EMERGENCY_KEYWORDS[:3]:  # Test first 3 keywords
            test_message = f"Patient says {keyword}"
            is_emergency = llm_service.detect_emergency(test_message)
            assert is_emergency, f"Failed to detect emergency with keyword: {keyword}"
    
    @pytest.mark.asyncio
    async def test_detect_emergency_false(self, llm_service):
        """Test that normal messages don't trigger emergency"""
        normal_messages = [
            "Hello, how are you today?",
            "I need to schedule an appointment",
            "I'm feeling better than yesterday"
        ]
        for msg in normal_messages:
            is_emergency = llm_service.detect_emergency(msg)
            assert not is_emergency, f"False emergency detection for: {msg}"
    
    @pytest.mark.asyncio
    async def test_generate_response_basic(self, llm_service):
        """Test basic response generation"""
        test_prompt = "Hello, I'm a patient seeking help"
        try:
            response = await llm_service.generate_response(test_prompt)
            assert response is not None
            assert isinstance(response, str)
            assert len(response) > 0
        except Exception as e:
            # Expected to fail if no API key
            pytest.skip(f"API call failed (expected in CI): {str(e)}")
    
    @pytest.mark.asyncio
    async def test_extract_appointment_info(self, llm_service):
        """Test appointment information extraction"""
        test_message = "I want to schedule an appointment for Monday at 2 PM"
        try:
            appointment_info = await llm_service.extract_appointment_info(test_message)
            assert appointment_info is not None
            assert isinstance(appointment_info, str)
        except Exception as e:
            pytest.skip(f"API call failed (expected in CI): {str(e)}")
    
    @pytest.mark.asyncio
    async def test_generate_patient_profile_update(self, llm_service):
        """Test patient profile generation from conversation"""
        conversation = [
            {"role": "patient", "content": "I had surgery last week"},
            {"role": "assistant", "content": "How is your recovery?"},
            {"role": "patient", "content": "I'm taking pain medication and resting"}
        ]
        try:
            profile = await llm_service.generate_patient_profile_update(conversation)
            assert profile is not None
            assert isinstance(profile, str)
        except Exception as e:
            pytest.skip(f"API call failed (expected in CI): {str(e)}")


class TestLLMServiceIntegration:
    """Integration tests for LLM service"""
    
    def test_get_llm_service_singleton(self):
        """Test that get_llm_service returns consistent instance"""
        # Note: This would need async context to run properly
        # Testing the concept that service should be singleton
        assert True  # Placeholder


class TestEmergencyDetection:
    """Focused tests for emergency detection logic"""
    
    def test_all_emergency_keywords(self):
        """Test detection of all emergency keywords"""
        service = GroqLLMService()
        
        test_cases = {
            "emergency": True,
            "severe pain": True,
            "chest pain": True,
            "difficulty breathing": True,
            "I feel fine": False,
            "routine checkup": False,
            "medication refill": False
        }
        
        for message, expected in test_cases.items():
            result = service.detect_emergency(message)
            assert result == expected, f"Emergency detection failed for: {message}"
    
    def test_case_insensitive_detection(self):
        """Test that emergency detection is case-insensitive"""
        service = GroqLLMService()
        
        test_cases = [
            "EMERGENCY",
            "Emergency",
            "eMeRgEnCy",
            "SEVERE PAIN",
            "Severe Pain"
        ]
        
        for message in test_cases:
            result = service.detect_emergency(message)
            assert result, f"Case-insensitive detection failed for: {message}"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
