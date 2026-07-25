"""
config.py
---------
Centralized configuration for the Wildlife Rescue Request Management System.

Using a class-based configuration keeps environment-specific settings
(development, production, testing) organized in one place and makes the
Flask app factory in app.py easy to configure with a single import.
"""

import os
from datetime import timedelta

# Base directory of the project - used to build absolute paths for the
# SQLite database file and the uploads folder.
BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    """Base configuration shared by every environment."""

    # Secret key used by Flask to sign session cookies and CSRF tokens.
    # In production this MUST be overridden via an environment variable.
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key-change-in-production")

    # SQLAlchemy database connection string. Defaults to a local SQLite
    # file stored inside the instance/ folder (Flask's recommended location
    # for files that should not be committed to version control).
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL", f"sqlite:///{os.path.join(BASE_DIR, 'instance', 'wildlife_rescue.db')}"
    )

    # Disable a legacy SQLAlchemy feature that adds unnecessary overhead.
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Folder where citizen-uploaded rescue photos are stored.
    UPLOAD_FOLDER = os.path.join(BASE_DIR, "static", "uploads")
    ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "gif", "webp"}
    MAX_CONTENT_LENGTH = 5 * 1024 * 1024  # 5 MB max upload size

    # Number of rescue requests shown per page in listing/search views.
    REQUESTS_PER_PAGE = 9

    # How long a "remember me" admin session stays valid.
    PERMANENT_SESSION_LIFETIME = timedelta(hours=8)

    # Demo administrator credentials, used only by the database seed script.
    # These exist purely for portfolio/demo purposes and should never be
    # relied upon in a real production deployment.
    ADMIN_USERNAME = os.environ.get("ADMIN_USERNAME", "admin")
    ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "Admin@123")


class DevelopmentConfig(Config):
    """Configuration used for local development."""

    DEBUG = True


class ProductionConfig(Config):
    """Configuration used when deployed to a real server."""

    DEBUG = False
    SESSION_COOKIE_SECURE = True
    SESSION_COOKIE_HTTPONLY = True


class TestingConfig(Config):
    """Configuration used when running automated tests."""

    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    WTF_CSRF_ENABLED = False


# Maps a simple string name (read from FLASK_ENV) to a config class so the
# app factory can select the right settings without a long if/elif chain.
config_by_name = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "testing": TestingConfig,
}
