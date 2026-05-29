"""
Centralized logging configuration for the AI Patient Recovery System.

Provides structured logging with both console and file output.
"""

import logging
import sys
from logging.handlers import RotatingFileHandler
from pathlib import Path
from app.core.config import settings


def setup_logging() -> logging.Logger:
    """
    Configure logging for the application.
    
    Returns:
        logging.Logger: Configured logger instance
    """
    logger = logging.getLogger("medical_ai")
    logger.setLevel(settings.LOG_LEVEL)
    
    # Log format
    log_format = logging.Formatter(
        fmt="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    
    # Console handler with UTF-8 encoding (fixes Windows emoji issues)
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(settings.LOG_LEVEL)
    console_handler.setFormatter(log_format)
    logger.addHandler(console_handler)
    
    # File handler (if LOG_FILE is specified)
    if settings.LOG_FILE:
        log_path = Path(settings.LOG_FILE)
        log_path.parent.mkdir(parents=True, exist_ok=True)
        
        file_handler = RotatingFileHandler(
            settings.LOG_FILE,
            maxBytes=10 * 1024 * 1024,  # 10MB
            backupCount=5
        )
        file_handler.setLevel(settings.LOG_LEVEL)
        file_handler.setFormatter(log_format)
        logger.addHandler(file_handler)
    
    return logger


# Create global logger
logger = setup_logging()
