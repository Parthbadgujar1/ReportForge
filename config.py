"""ReportForge configuration."""
import os
from dotenv import load_dotenv
from cryptography.fernet import Fernet

load_dotenv()

class Config:
    SECRET_KEY = os.getenv("SECRET_KEY") or os.urandom(24).hex()
    MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/reportforge")
    DB_NAME = os.getenv("DB_NAME", "reportforge")
    MAX_CONTENT_LENGTH = 25 * 1024 * 1024  # 25 MB
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_HTTPONLY = True
    # Encryption key for API keys at rest
    ENCRYPTION_KEY = os.getenv("ENCRYPTION_KEY") or Fernet.generate_key().decode()
    # Admin email (first registered admin)
    ADMIN_EMAIL = os.getenv("ADMIN_EMAIL", "admin@reportforge.local")
