"""
app.py
------
Entry point of the Wildlife Rescue Request Management System.

This file uses the "Application Factory" pattern (create_app) instead of
creating a global `app = Flask(__name__)` at import time. Benefits:

- Multiple configurations (development / testing / production) can be
  plugged in cleanly.
- Extensions (db, login_manager) are created once in extensions.py and
  bound to the app here, avoiding circular imports between models,
  forms and routes.
- Makes automated testing much easier, since each test can spin up a
  fresh app instance with TestingConfig.

To run the app locally:
    python app.py
"""

import os
from datetime import datetime

from flask import Flask, render_template

from config import config_by_name
from extensions import db, login_manager


def create_app(config_name=None):
    """
    Build and configure a Flask application instance.

    Args:
        config_name (str): one of "development", "production", "testing".
                            Defaults to the FLASK_ENV environment variable,
                            or "development" if that is not set.

    Returns:
        Flask: a fully configured Flask application, ready to run.
    """
    if config_name is None:
        config_name = os.environ.get("FLASK_ENV", "development")

    app = Flask(__name__)
    app.config.from_object(config_by_name[config_name])

    # Make sure the instance/ and uploads/ folders exist before the app
    # tries to write the SQLite file or any uploaded photos into them.
    os.makedirs(os.path.join(app.root_path, "instance"), exist_ok=True)
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

    _register_extensions(app)
    _register_blueprints(app)
    _register_error_handlers(app)
    _register_template_helpers(app)
    _register_cli_commands(app)

    return app


def _register_extensions(app):
    """Bind shared extensions (SQLAlchemy, Flask-Login) to this app instance."""
    db.init_app(app)
    login_manager.init_app(app)

    # Flask-Login needs to know how to load a user object from the ID
    # stored in the session cookie. Importing Admin here (rather than at
    # module load time) keeps this file free of circular imports.
    from models import Admin

    @login_manager.user_loader
    def load_user(user_id):
        return Admin.query.get(int(user_id))


def _register_blueprints(app):
    """Attach the public and admin Blueprints to the application."""
    from routes.public import public_bp
    from routes.admin import admin_bp

    app.register_blueprint(public_bp)
    app.register_blueprint(admin_bp, url_prefix="/admin")


def _register_error_handlers(app):
    """Register custom, user-friendly error pages for common HTTP errors."""

    @app.errorhandler(404)
    def page_not_found(error):
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def internal_server_error(error):
        # Roll back any partially-committed database session so a failed
        # request never leaves the database connection in a broken state.
        db.session.rollback()
        return render_template("errors/500.html"), 500

    @app.errorhandler(413)
    def file_too_large(error):
        return render_template("errors/500.html", message="Uploaded file is too large (max 5 MB)."), 413


def _register_template_helpers(app):
    """Expose small helper values/functions to every Jinja2 template."""

    @app.context_processor
    def inject_globals():
        return {
            "current_year": datetime.utcnow().year,
            "site_name": "National Wildlife Rescue Portal",
        }


def _register_cli_commands(app):
    """
    Register custom `flask` CLI commands for common maintenance tasks.

    Usage:
        flask init-db      -> creates all database tables
        flask seed-db      -> populates demo data (admin + sample requests)
    """

    @app.cli.command("init-db")
    def init_db_command():
        """Create all database tables defined in models/models.py."""
        with app.app_context():
            db.create_all()
        print("Database tables created successfully.")

    @app.cli.command("seed-db")
    def seed_db_command():
        """Populate the database with a demo admin and sample rescue requests."""
        from seed_data import run_seed

        with app.app_context():
            run_seed(app)
        print("Database seeded with demo data.")


# Create the application instance used by `python app.py` and by WSGI
# servers such as gunicorn (`gunicorn app:app`).
app = create_app()


if __name__ == '__main__':
    with app.app_context():
        db.create_all()  # <--- This line creates all missing database tables automatically
        
    app.run(debug=True)
