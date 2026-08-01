import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-secret-key')
    MYSQL_HOST = os.environ.get('MYSQL_HOST', 'localhost')
    MYSQL_USER = os.environ.get('MYSQL_USER', 'aiuser')
    MYSQL_PASSWORD = os.environ.get('MYSQL_PASSWORD', 'ai123')
    MYSQL_DATABASE = os.environ.get('MYSQL_DATABASE', 'ai_resume_screening')
    MYSQL_AUTH_PLUGIN = os.environ.get('MYSQL_AUTH_PLUGIN', 'mysql_native_password')
    UPLOAD_FOLDER = os.path.join(BASE_DIR, 'static', 'uploads')
    ALLOWED_EXTENSIONS = {'pdf', 'docx'}
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024
