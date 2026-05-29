"""
Configuration and Environment Tests
Tests that settings are loaded correctly
"""

import pytest
import os
from app.core.config import settings


class TestConfigurationLoading:
    """Test configuration loading from environment"""
    
    def test_settings_instance(self):
        """Test that settings object is created"""
        assert settings is not None
    
    def test_required_settings_exist(self):
        """Test that required settings are defined"""
        # Settings that should always exist
        required_attributes = [
            "ENVIRONMENT",
            "DEBUG",
            "LOG_LEVEL",
            "CLINIC_NAME",
            "LLM_TEMPERATURE"
        ]
        
        for attr in required_attributes:
            assert hasattr(settings, attr), f"Missing setting: {attr}"
    
    def test_groq_api_key_validation(self):
        """Test GROQ_API_KEY is set (from .env)"""
        # Should have API key from .env file
        assert hasattr(settings, "GROQ_API_KEY")
        # In production, should not be empty
        # In testing with .env.example, might be placeholder
    
    def test_environment_value(self):
        """Test environment is set correctly"""
        assert settings.ENVIRONMENT in ["development", "testing", "production"]
    
    def test_log_level_valid(self):
        """Test log level is valid"""
        valid_levels = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
        assert settings.LOG_LEVEL in valid_levels
    
    def test_temperature_in_valid_range(self):
        """Test LLM temperature is in valid range"""
        assert 0.0 <= settings.LLM_TEMPERATURE <= 1.0
    
    def test_clinic_name_not_empty(self):
        """Test clinic name is configured"""
        assert settings.CLINIC_NAME and len(settings.CLINIC_NAME) > 0


class TestDatabaseConfiguration:
    """Test database configuration"""
    
    def test_database_url_format(self):
        """Test database URL format if configured"""
        if hasattr(settings, "DATABASE_URL"):
            db_url = settings.DATABASE_URL
            # Should contain postgresql or be development default
            assert "postgresql" in db_url or "memory" in db_url.lower()


class TestLoggingConfiguration:
    """Test logging configuration"""
    
    def test_log_level_attribute(self):
        """Test log level is set"""
        assert hasattr(settings, "LOG_LEVEL")
        assert settings.LOG_LEVEL is not None
    
    def test_log_file_path(self):
        """Test log file path is configured if needed"""
        if hasattr(settings, "LOG_FILE"):
            log_file = settings.LOG_FILE
            # Should be a valid path format
            assert isinstance(log_file, str)


class TestSettingsValidation:
    """Test settings validation"""
    
    def test_settings_not_none(self):
        """Test no critical settings are None"""
        # Clinic name should always be set
        assert settings.CLINIC_NAME is not None
    
    def test_environment_is_string(self):
        """Test environment is string type"""
        assert isinstance(settings.ENVIRONMENT, str)
    
    def test_debug_is_boolean(self):
        """Test debug is boolean"""
        assert isinstance(settings.DEBUG, bool)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
