"""
Logging utilities for comprehensive logging and monitoring
"""
import logging
import os
import sys
from datetime import datetime
from logging.handlers import RotatingFileHandler
from config import Config

class LogManager:
    def __init__(self, log_file: str = None, log_level: str = None):
        self.log_file = log_file or Config.LOG_FILE
        self.log_level = getattr(logging, log_level or Config.LOG_LEVEL.upper())
        self.logger = None
        self.setup_logging()
    
    def setup_logging(self):
        """Setup comprehensive logging configuration"""
        # Create logs directory if it doesn't exist
        log_dir = os.path.dirname(self.log_file)
        if log_dir and not os.path.exists(log_dir):
            os.makedirs(log_dir)
        
        # Create logger
        self.logger = logging.getLogger('ClockAutomation')
        self.logger.setLevel(self.log_level)
        
        # Clear existing handlers
        self.logger.handlers.clear()
        
        # Create formatters
        detailed_formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s'
        )
        
        simple_formatter = logging.Formatter(
            '%(asctime)s - %(levelname)s - %(message)s'
        )
        
        # Console handler
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(logging.INFO)
        console_handler.setFormatter(simple_formatter)
        
        # File handler with rotation
        file_handler = RotatingFileHandler(
            self.log_file,
            maxBytes=10*1024*1024,  # 10MB
            backupCount=5
        )
        file_handler.setLevel(self.log_level)
        file_handler.setFormatter(detailed_formatter)
        
        # Add handlers to logger
        self.logger.addHandler(console_handler)
        self.logger.addHandler(file_handler)
        
        # Log initial setup
        self.logger.info("Logging system initialized")
        self.logger.info(f"Log file: {os.path.abspath(self.log_file)}")
        self.logger.info(f"Log level: {logging.getLevelName(self.log_level)}")
    
    def get_logger(self, name: str = None) -> logging.Logger:
        """Get logger instance"""
        if name:
            return logging.getLogger(f'ClockAutomation.{name}')
        return self.logger
    
    def log_operation_start(self, operation: str, details: str = ""):
        """Log the start of an operation"""
        message = f"Starting operation: {operation}"
        if details:
            message += f" - {details}"
        self.logger.info(message)
    
    def log_operation_success(self, operation: str, details: str = ""):
        """Log the successful completion of an operation"""
        message = f"Operation completed successfully: {operation}"
        if details:
            message += f" - {details}"
        self.logger.info(message)
    
    def log_operation_failure(self, operation: str, error: str, details: str = ""):
        """Log the failure of an operation"""
        message = f"Operation failed: {operation} - Error: {error}"
        if details:
            message += f" - {details}"
        self.logger.error(message)
    
    def log_retry_attempt(self, operation: str, attempt: int, max_attempts: int, reason: str = ""):
        """Log a retry attempt"""
        message = f"Retry attempt {attempt}/{max_attempts} for operation: {operation}"
        if reason:
            message += f" - Reason: {reason}"
        self.logger.warning(message)
    
    def log_time_info(self, current_time: str, next_action: str = None, time_until_next: int = None):
        """Log time-related information"""
        message = f"Current PHT time: {current_time}"
        if next_action:
            message += f" - Next action: {next_action}"
        if time_until_next is not None:
            message += f" - Time until next action: {time_until_next} minutes"
        self.logger.info(message)
    
    def log_web_action(self, action: str, element: str, success: bool, details: str = ""):
        """Log web automation actions"""
        status = "SUCCESS" if success else "FAILED"
        message = f"Web action {status}: {action} on element: {element}"
        if details:
            message += f" - {details}"
        
        if success:
            self.logger.info(message)
        else:
            self.logger.error(message)
    
    def log_schedule_check(self, should_execute: bool, reason: str = ""):
        """Log schedule check results"""
        status = "SHOULD EXECUTE" if should_execute else "NO ACTION NEEDED"
        message = f"Schedule check: {status}"
        if reason:
            message += f" - {reason}"
        self.logger.info(message)
    
    def log_performance_metrics(self, operation: str, duration: float, success: bool):
        """Log performance metrics for operations"""
        status = "SUCCESS" if success else "FAILED"
        self.logger.info(f"Performance: {operation} completed in {duration:.2f}s - {status}")
    
    def log_system_status(self, status: str, details: str = ""):
        """Log system status information"""
        message = f"System status: {status}"
        if details:
            message += f" - {details}"
        self.logger.info(message)
    
    def log_error_with_context(self, error: Exception, context: str = "", operation: str = ""):
        """Log error with full context"""
        error_type = type(error).__name__
        error_message = str(error)
        
        message = f"Error in {operation}: {error_type} - {error_message}"
        if context:
            message += f" - Context: {context}"
        
        self.logger.error(message, exc_info=True)
    
    def log_security_event(self, event: str, user: str = "", ip: str = "", details: str = ""):
        """Log security-related events"""
        message = f"Security event: {event}"
        if user:
            message += f" - User: {user}"
        if ip:
            message += f" - IP: {ip}"
        if details:
            message += f" - {details}"
        
        self.logger.warning(message)
    
    def cleanup_old_logs(self, days_to_keep: int = 30):
        """Clean up old log files"""
        try:
            import glob
            import time
            
            current_time = time.time()
            cutoff_time = current_time - (days_to_keep * 24 * 60 * 60)
            
            log_dir = os.path.dirname(self.log_file)
            if not log_dir:
                log_dir = "."
            
            # Find old log files
            old_logs = glob.glob(os.path.join(log_dir, "*.log.*"))
            
            for old_log in old_logs:
                if os.path.getmtime(old_log) < cutoff_time:
                    os.remove(old_log)
                    self.logger.info(f"Removed old log file: {old_log}")
                    
        except Exception as e:
            self.logger.error(f"Failed to cleanup old logs: {str(e)}")
    
    def get_log_summary(self) -> dict:
        """Get a summary of recent log activity"""
        try:
            if not os.path.exists(self.log_file):
                return {"error": "Log file not found"}
            
            with open(self.log_file, 'r') as f:
                lines = f.readlines()
            
            # Count log levels
            level_counts = {}
            recent_errors = []
            
            for line in lines[-100:]:  # Last 100 lines
                if ' - ERROR - ' in line:
                    level_counts['ERROR'] = level_counts.get('ERROR', 0) + 1
                    recent_errors.append(line.strip())
                elif ' - WARNING - ' in line:
                    level_counts['WARNING'] = level_counts.get('WARNING', 0) + 1
                elif ' - INFO - ' in line:
                    level_counts['INFO'] = level_counts.get('INFO', 0) + 1
            
            return {
                "total_lines": len(lines),
                "level_counts": level_counts,
                "recent_errors": recent_errors[-5:],  # Last 5 errors
                "log_file_size": os.path.getsize(self.log_file)
            }
            
        except Exception as e:
            return {"error": f"Failed to analyze logs: {str(e)}"}
