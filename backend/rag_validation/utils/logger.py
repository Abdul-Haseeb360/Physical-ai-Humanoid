import logging
import sys
from datetime import datetime
from pathlib import Path
from rag_validation.config import Config


class ValidationLogger:
    """Utility class for logging validation activities"""

    def __init__(self, name: str = "rag_validation", log_file: str = None):
        """Initialize the logger with the specified name and optional log file"""
        self.logger = logging.getLogger(name)
        self.logger.setLevel(getattr(logging, Config.LOG_LEVEL))

        # Prevent adding multiple handlers if logger already exists
        if self.logger.handlers:
            return

        # Create formatter
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )

        # Console handler
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setFormatter(formatter)
        self.logger.addHandler(console_handler)

        # File handler if specified
        if log_file:
            file_path = Path(log_file)
            file_path.parent.mkdir(parents=True, exist_ok=True)
            file_handler = logging.FileHandler(file_path)
            file_handler.setFormatter(formatter)
            self.logger.addHandler(file_handler)

    def debug_with_context(self, message: str, context: dict = None):
        """Log a debug message with additional context information"""
        if context:
            message += f" | Context: {context}"
        self.logger.debug(message)

    def info_with_context(self, message: str, context: dict = None):
        """Log an info message with additional context information"""
        if context:
            message += f" | Context: {context}"
        self.logger.info(message)

    def warning_with_context(self, message: str, context: dict = None):
        """Log a warning message with additional context information"""
        if context:
            message += f" | Context: {context}"
        self.logger.warning(message)

    def error_with_context(self, message: str, exception: Exception = None, context: dict = None):
        """Log an error message with exception details and additional context"""
        if exception:
            message += f" | Exception: {type(exception).__name__}: {str(exception)}"
        if context:
            message += f" | Context: {context}"
        self.logger.error(message)

    def info(self, message: str):
        """Log an info message"""
        self.logger.info(message)

    def warning(self, message: str):
        """Log a warning message"""
        self.logger.warning(message)

    def error(self, message: str):
        """Log an error message"""
        self.logger.error(message)

    def debug(self, message: str):
        """Log a debug message"""
        self.logger.debug(message)

    def log_validation_result(self, validation_id: str, status: str, details: dict = None):
        """Log a validation result with structured information"""
        message = f"Validation {validation_id}: {status}"
        if details:
            message += f" - Details: {details}"
        self.logger.info(message)

    def log_validation_run(self, run_id: str, status: str, metrics: dict = None):
        """Log a validation run with structured information"""
        message = f"Validation Run {run_id}: {status}"
        if metrics:
            message += f" - Metrics: {metrics}"
        self.logger.info(message)


# Global logger instance
validation_logger = ValidationLogger()