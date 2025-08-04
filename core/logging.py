"""
Logging management using OOP principles
"""

import logging
from typing import Optional, Dict, Any
from datetime import datetime
from flask import Flask, request


class LogFormatter:
    """
    Custom log formatter
    """
    
    def __init__(self, include_timestamp: bool = True, include_level: bool = True):
        """
        Initialize log formatter
        
        Args:
            include_timestamp: Include timestamp in logs
            include_level: Include log level in logs
        """
        self.include_timestamp = include_timestamp
        self.include_level = include_level
    
    def format_log(self, message: str, level: str, **kwargs) -> str:
        """
        Format log message
        
        Args:
            message: Log message
            level: Log level
            **kwargs: Additional log data
            
        Returns:
            Formatted log message
        """
        parts = []
        
        if self.include_timestamp:
            parts.append(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}]")
        
        if self.include_level:
            parts.append(f"[{level.upper()}]")
        
        parts.append(message)
        
        if kwargs:
            parts.append(f" | {kwargs}")
        
        return " ".join(parts)


class LogHandler:
    """
    Abstract base class for log handlers
    """
    
    def __init__(self, formatter: LogFormatter):
        """
        Initialize log handler
        
        Args:
            formatter: Log formatter
        """
        self.formatter = formatter
    
    def log(self, message: str, level: str, **kwargs) -> None:
        """
        Log message
        
        Args:
            message: Log message
            level: Log level
            **kwargs: Additional log data
        """
        raise NotImplementedError("Subclasses must implement log method")


class ConsoleLogHandler(LogHandler):
    """
    Console log handler
    """
    
    def log(self, message: str, level: str, **kwargs) -> None:
        """Log to console"""
        formatted_message = self.formatter.format_log(message, level, **kwargs)
        print(formatted_message)


class FileLogHandler(LogHandler):
    """
    File log handler
    """
    
    def __init__(self, formatter: LogFormatter, filename: str):
        """
        Initialize file log handler
        
        Args:
            formatter: Log formatter
            filename: Log file name
        """
        super().__init__(formatter)
        self.filename = filename
    
    def log(self, message: str, level: str, **kwargs) -> None:
        """Log to file"""
        formatted_message = self.formatter.format_log(message, level, **kwargs)
        with open(self.filename, 'a', encoding='utf-8') as f:
            f.write(formatted_message + '\n')


class LoggingManager:
    """
    Logging manager using OOP principles
    """
    
    def __init__(self):
        """Initialize logging manager"""
        self.handlers: Dict[str, LogHandler] = {}
        self.formatter = LogFormatter()
        self._setup_default_handlers()
    
    def _setup_default_handlers(self) -> None:
        """Setup default log handlers"""
        # Console handler
        self.add_handler('console', ConsoleLogHandler(self.formatter))
        
        # File handlers (create logs directory if needed)
        import os
        os.makedirs('logs', exist_ok=True)
        self.add_handler('error', FileLogHandler(self.formatter, 'logs/error.log'))
        self.add_handler('access', FileLogHandler(self.formatter, 'logs/access.log'))
    
    def add_handler(self, name: str, handler: LogHandler) -> None:
        """
        Add log handler
        
        Args:
            name: Handler name
            handler: Log handler
        """
        self.handlers[name] = handler
    
    def remove_handler(self, name: str) -> None:
        """
        Remove log handler
        
        Args:
            name: Handler name
        """
        if name in self.handlers:
            del self.handlers[name]
    
    def log(self, message: str, level: str = 'INFO', **kwargs) -> None:
        """
        Log message to all handlers
        
        Args:
            message: Log message
            level: Log level
            **kwargs: Additional log data
        """
        for handler in self.handlers.values():
            handler.log(message, level, **kwargs)
    
    def log_info(self, message: str, **kwargs) -> None:
        """Log info message"""
        self.log(message, 'INFO', **kwargs)
    
    def log_error(self, message: str, **kwargs) -> None:
        """Log error message"""
        self.log(message, 'ERROR', **kwargs)
    
    def log_warning(self, message: str, **kwargs) -> None:
        """Log warning message"""
        self.log(message, 'WARNING', **kwargs)
    
    def log_debug(self, message: str, **kwargs) -> None:
        """Log debug message"""
        self.log(message, 'DEBUG', **kwargs)
    
    def setup_logging(self, app: Flask) -> None:
        """
        Setup logging for Flask app
        
        Args:
            app: Flask application
        """
        # Setup Flask request logging
        @app.before_request
        def log_request():
            self.log_info(
                "Request received",
                method=request.method,
                path=request.path,
                ip=request.remote_addr,
                user_agent=request.headers.get('User-Agent')
            )
        
        @app.after_request
        def log_response(response):
            self.log_info(
                "Response sent",
                status_code=response.status_code,
                content_length=len(response.get_data())
            )
            return response
        
        # Setup error logging
        @app.errorhandler(Exception)
        def log_exception(error):
            self.log_error(
                "Unhandled exception",
                error=str(error),
                path=request.path,
                method=request.method
            )
            return {"error": "Internal server error"}, 500 