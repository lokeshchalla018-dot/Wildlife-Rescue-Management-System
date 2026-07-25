"""
extensions.py
-------------
Flask extensions are instantiated here, WITHOUT being bound to an app yet.
They get bound to the real Flask app later inside the app factory
(app.py -> create_app()) using extension.init_app(app).

Keeping extensions in their own module (instead of creating them directly
inside app.py) is a standard Flask pattern that avoids circular imports:
models.py, routes/*.py and forms.py can all safely `from extensions import db`
without needing to import the app itself.
"""

from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager

# The single SQLAlchemy database object used by every model in the app.
db = SQLAlchemy()

# Flask-Login manager, responsible for tracking the logged-in admin user
# across requests via a secure session cookie.
login_manager = LoginManager()

# Where Flask-Login should send an anonymous user who tries to access a
# route protected by @login_required.
login_manager.login_view = "admin.login"
login_manager.login_message = "Please log in to access the admin panel."
login_manager.login_message_category = "warning"
