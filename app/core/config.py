"""
Environment configuration management for the AI Patient Recovery System.

This module loads all environment variables and provides centralized configuration.
Supports both .env files and system environment variables.
"""

import os
from typing import Optional
from dotenv import load_dotenv

# Load .env file if it exists
load_dotenv()


class Settings:
    """Application settings loaded from environment variables."""

    # API Keys
    GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")
    
    # Database Configuration
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL",
        "postgresql+asyncpg://user:password@localhost:5432/medical_ai_db"
    )
    
    # LLM Configuration
    LLM_MODEL: str = os.getenv("LLM_MODEL", "llama3-70b-versatile")
    LLM_TEMPERATURE: float = float(os.getenv("LLM_TEMPERATURE", "0.3"))
    LLM_MAX_TOKENS: int = int(os.getenv("LLM_MAX_TOKENS", "1024"))
    
    # Application Configuration
    APP_NAME: str = "AI Patient Recovery & Follow-Up Automation System"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = os.getenv("DEBUG", "False").lower() == "true"
    ENVIRONMENT: str = os.getenv("ENVIRONMENT", "development")
    
    # Clinic Configuration
    CLINIC_NAME: str = os.getenv("CLINIC_NAME", "Good Health Clinic")
    CLINIC_TIMEZONE: str = os.getenv("CLINIC_TIMEZONE", "UTC")
    
    # API Configuration
    API_TITLE: str = "Medical AI Assistant API"
    API_DESCRIPTION: str = "REST API for AI Patient Recovery & Follow-Up Automation"
    API_VERSION: str = "v1"
    DOCS_URL: str = "/api/docs"
    OPENAPI_URL: str = "/api/openapi.json"
    
    # Logging
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    LOG_FILE: Optional[str] = os.getenv("LOG_FILE", None)
    
    # Security (for future JWT implementation)
    SECRET_KEY: str = os.getenv("SECRET_KEY", "your-secret-key-change-in-production")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # Healthcare Workflow
    EMERGENCY_ESCALATION_ENABLED: bool = os.getenv("EMERGENCY_ESCALATION_ENABLED", "true").lower() == "true"
    EMERGENCY_CONTACT_PHONE: str = os.getenv("EMERGENCY_CONTACT_PHONE", "+1-800-EMERGENCY")
    
    # Appointment Configuration
    APPOINTMENT_REMINDER_HOURS: int = int(os.getenv("APPOINTMENT_REMINDER_HOURS", "24"))
    MAX_FOLLOW_UP_DAYS: int = int(os.getenv("MAX_FOLLOW_UP_DAYS", "30"))
    
    # Twilio/Voice Configuration (for future integration)
    TWILIO_ACCOUNT_SID: Optional[str] = os.getenv("TWILIO_ACCOUNT_SID", None)
    TWILIO_AUTH_TOKEN: Optional[str] = os.getenv("TWILIO_AUTH_TOKEN", None)
    TWILIO_FROM_NUMBER: Optional[str] = os.getenv("TWILIO_FROM_NUMBER", None)
    
    @classmethod
    def validate(cls) -> bool:
        """
        Validate critical configuration values.
        
        Returns:
            bool: True if all critical configs are valid
            
        Raises:
            ValueError: If critical configuration is missing
        """
        if not cls.GROQ_API_KEY:
            raise ValueError(
                "GROQ_API_KEY environment variable is not set. "
                "Get your free API key from: https://console.groq.com/keys"
            )
        
        if "postgresql" not in cls.DATABASE_URL and cls.ENVIRONMENT != "development":
            raise ValueError(
                "DATABASE_URL must be a valid PostgreSQL connection string. "
                "Format: postgresql+asyncpg://user:password@host:port/database"
            )
        
        return True


# Create global settings instance
settings = Settings()

# Validate on import (development mode can skip database validation)
if settings.ENVIRONMENT != "development" or settings.GROQ_API_KEY:
    try:
        settings.validate()
    except ValueError as e:
        if settings.ENVIRONMENT == "production":
            raise
        print(f"[WARN] Configuration Warning: {e}")
