"""
Application-wide constants for the AI Patient Recovery System.

Defines enums, status codes, and fixed values used throughout the application.
"""

from enum import Enum


class PatientStatus(str, Enum):
    """Patient workflow status states."""
    NEW_PATIENT = "new_patient"
    ACTIVE = "active"
    RECOVERY = "post_treatment_recovery"
    MEDICATION_REMINDER = "medication_reminder"
    MISSED_APPOINTMENT = "missed_appointment"
    EMERGENCY = "emergency_symptom"
    UNAVAILABLE = "patient_unavailable"
    APPOINTMENT_CONFIRMED = "appointment_confirmed"
    COMPLETED = "completed"


class ConversationType(str, Enum):
    """Types of conversations the system can have."""
    APPOINTMENT_SCHEDULING = "appointment_scheduling"
    FOLLOW_UP = "follow_up"
    MEDICATION_REMINDER = "medication_reminder"
    EMERGENCY_ESCALATION = "emergency_escalation"
    GENERAL_INQUIRY = "general_inquiry"
    VOICE_CALL = "voice_call"


class EscalationSeverity(str, Enum):
    """Severity levels for patient escalations."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class AppointmentStatus(str, Enum):
    """Status of patient appointments."""
    SCHEDULED = "scheduled"
    CONFIRMED = "confirmed"
    CANCELLED = "cancelled"
    NO_SHOW = "no_show"
    COMPLETED = "completed"
    RESCHEDULED = "rescheduled"


class CallStatus(str, Enum):
    """Status of simulated voice calls."""
    INITIATED = "initiated"
    RINGING = "ringing"
    CONNECTED = "connected"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    REJECTED = "rejected"


# Emergency keywords for detection
EMERGENCY_KEYWORDS = [
    "emergency",
    "severe pain",
    "chest pain",
    "difficulty breathing",
    "bleeding",
    "unconscious",
    "critical",
    "urgent",
    "911",
    "ambulance",
    "hospital",
]

# System prompt templates (detailed prompts in app/prompts/system_prompts.py)
PROMPT_VERSION = "1.0"

# Default response timeouts (in seconds)
LLM_RESPONSE_TIMEOUT = 30
DATABASE_TIMEOUT = 10

# Pagination
DEFAULT_PAGE_SIZE = 20
MAX_PAGE_SIZE = 100
