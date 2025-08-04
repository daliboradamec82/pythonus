"""
Configuration management using OOP principles
"""

import os
from typing import Dict, Any, List
from dataclasses import dataclass
import secrets


@dataclass
class DatabaseConfig:
    """Database configuration data class"""
    uri: str
    name: str
    host: str
    port: int
    username: str = None
    password: str = None


@dataclass
class SecurityConfig:
    """Security configuration data class"""
    jwt_secret: str
    jwt_expires_in: str
    refresh_token_secret: str
    refresh_token_expires_in: str
    session_secret: str
    bcrypt_rounds: int = 12


@dataclass
class EmailConfig:
    """Email configuration data class"""
    smtp_host: str
    smtp_port: int
    smtp_user: str
    smtp_pass: str
    use_tls: bool = True


class ConfigSettings:
    """
    Configuration settings using environment variables
    """
    
    def __init__(self):
        # Server Configuration
        self.HOST = os.getenv("HOST", "0.0.0.0")
        self.PORT = int(os.getenv("PORT", "5000"))
        self.DEBUG = os.getenv("DEBUG", "False").lower() == "true"
        self.ENVIRONMENT = os.getenv("FLASK_ENV", "development")
        
        # Database Configuration
        self.MONGODB_URI = os.getenv("MONGODB_URI", "mongodb://localhost:27017")
        self.REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379")
        
        # JWT Configuration - BEZPEČNĚJŠÍ VÝCHOZÍ HODNOTY
        self.JWT_SECRET = os.getenv("JWT_SECRET", secrets.token_urlsafe(64))
        self.JWT_EXPIRES_IN = os.getenv("JWT_EXPIRES_IN", "1h")  # Kratší expirace
        self.REFRESH_TOKEN_SECRET = os.getenv("REFRESH_TOKEN_SECRET", secrets.token_urlsafe(64))
        self.REFRESH_TOKEN_EXPIRES_IN = os.getenv("REFRESH_TOKEN_EXPIRES_IN", "7d")
        
        # Session Configuration
        self.SESSION_SECRET = os.getenv("SESSION_SECRET", secrets.token_urlsafe(64))
        self.SESSION_COOKIE_SECURE = os.getenv("SESSION_COOKIE_SECURE", "True").lower() == "true"  # HTTPS default
        self.SESSION_COOKIE_HTTPONLY = os.getenv("SESSION_COOKIE_HTTPONLY", "True").lower() == "true"
        
        # Email Configuration
        self.SMTP_HOST = os.getenv("SMTP_HOST", "smtp.gmail.com")
        self.SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
        self.SMTP_USER = os.getenv("SMTP_USER", "")
        self.SMTP_PASS = os.getenv("SMTP_PASS", "")
        
        # Frontend URL (for CORS)
        self.FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:3000")
        
        # Rate Limiting - PŘÍSNĚJŠÍ LIMITY
        self.RATE_LIMIT_WINDOW_MS = int(os.getenv("RATE_LIMIT_WINDOW_MS", "60000"))  # 1 minuta
        self.RATE_LIMIT_MAX_REQUESTS = int(os.getenv("RATE_LIMIT_MAX_REQUESTS", "30"))  # 30 requestů/min
        
        # Security Configuration
        self.BCRYPT_ROUNDS = int(os.getenv("BCRYPT_ROUNDS", "14"))  # Více rounds
        self.PASSWORD_PEPPER = os.getenv("PASSWORD_PEPPER", secrets.token_urlsafe(32))


class ConfigManager:
    """
    Configuration manager using OOP principles
    """
    
    def __init__(self, config_path: str = None):
        """
        Initialize configuration manager
        
        Args:
            config_path: Path to configuration file
        """
        self.config_path = config_path
        self._settings = ConfigSettings()
        self._load_environment()
    
    def _load_environment(self) -> None:
        """Load environment variables"""
        if self.config_path and os.path.exists(self.config_path):
            # Load from file if needed
            pass
    
    def get_config(self) -> Dict[str, Any]:
        """
        Get Flask configuration dictionary
        
        Returns:
            Configuration dictionary
        """
        return {
            'SECRET_KEY': self._settings.SESSION_SECRET,
            'DEBUG': self._settings.DEBUG,
            'TESTING': self._settings.ENVIRONMENT == 'testing',
            'SESSION_COOKIE_SECURE': self._settings.SESSION_COOKIE_SECURE,
            'SESSION_COOKIE_HTTPONLY': self._settings.SESSION_COOKIE_HTTPONLY,
            'JWT_SECRET_KEY': self._settings.JWT_SECRET,
            'JWT_ACCESS_TOKEN_EXPIRES': self._settings.JWT_EXPIRES_IN,
            'JWT_REFRESH_TOKEN_EXPIRES': self._settings.REFRESH_TOKEN_EXPIRES_IN,
        }
    
    def get_database_config(self) -> DatabaseConfig:
        """
        Get database configuration
        
        Returns:
            Database configuration object
        """
        return DatabaseConfig(
            uri=self._settings.MONGODB_URI,
            name="pythonus_db",
            host="localhost",
            port=27017
        )
    
    def get_security_config(self) -> SecurityConfig:
        """
        Get security configuration
        
        Returns:
            Security configuration object
        """
        return SecurityConfig(
            jwt_secret=self._settings.JWT_SECRET,
            jwt_expires_in=self._settings.JWT_EXPIRES_IN,
            refresh_token_secret=self._settings.REFRESH_TOKEN_SECRET,
            refresh_token_expires_in=self._settings.REFRESH_TOKEN_EXPIRES_IN,
            session_secret=self._settings.SESSION_SECRET,
            bcrypt_rounds=12
        )
    
    def get_email_config(self) -> EmailConfig:
        """
        Get email configuration
        
        Returns:
            Email configuration object
        """
        return EmailConfig(
            smtp_host=self._settings.SMTP_HOST,
            smtp_port=self._settings.SMTP_PORT,
            smtp_user=self._settings.SMTP_USER,
            smtp_pass=self._settings.SMTP_PASS,
            use_tls=True
        )
    
    def get_cors_origins(self) -> List[str]:
        """
        Get CORS origins
        
        Returns:
            List of allowed origins
        """
        return [
            self._settings.FRONTEND_URL,
            "http://localhost:3000",
            "http://localhost:4200"
        ]
    
    def get_rate_limit_config(self) -> Dict[str, Any]:
        """
        Get rate limiting configuration
        
        Returns:
            Rate limiting configuration
        """
        return {
            'window_ms': self._settings.RATE_LIMIT_WINDOW_MS,
            'max_requests': self._settings.RATE_LIMIT_MAX_REQUESTS
        }
    
    def is_development(self) -> bool:
        """Check if running in development mode"""
        return self._settings.ENVIRONMENT == 'development'
    
    def is_production(self) -> bool:
        """Check if running in production mode"""
        return self._settings.ENVIRONMENT == 'production'
    
    def is_testing(self) -> bool:
        """Check if running in testing mode"""
        return self._settings.ENVIRONMENT == 'testing' 