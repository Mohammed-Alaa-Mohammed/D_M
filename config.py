import os
from datetime import timedelta

class Config:
    # Security
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'your-super-secret-key-change-this-in-production'
    
    # Database
    DATABASE_PATH = 'users.db'
    
    # Session
    PERMANENT_SESSION_LIFETIME = timedelta(hours=24)
    SESSION_COOKIE_SECURE = True  # Only send cookies over HTTPS in production
    SESSION_COOKIE_HTTPONLY = True  # Prevent XSS attacks
    SESSION_COOKIE_SAMESITE = 'Lax'  # CSRF protection
    
    # Application settings
    MAX_LOGIN_ATTEMPTS = 5
    PASSWORD_MIN_LENGTH = 6
    
    # Contact info
    WHATSAPP_NUMBER = '+966538886324'
    DEVELOPER_NAME = 'محمد علاء محمد'
    COPYRIGHT_YEARS = '2025 - 2026'

class DevelopmentConfig(Config):
    DEBUG = True
    SESSION_COOKIE_SECURE = False  # Allow HTTP in development

class ProductionConfig(Config):
    DEBUG = False
    # Add production-specific settings here

# Choose configuration based on environment
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}