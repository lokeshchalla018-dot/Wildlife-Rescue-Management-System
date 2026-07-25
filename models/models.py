"""
models/models.py
-----------------
SQLAlchemy ORM models for the Wildlife Rescue Request Management System.

Two tables are defined:

1. RescueRequest - one row per animal rescue report submitted by a citizen.
2. Admin         - one row per wildlife rescue officer who can log in to
                    the admin panel and manage requests.

Keeping the model layer completely separate from routes/forms/templates is
what makes this an MVC-style Flask application: models only know about
data and data rules, never about HTTP requests or HTML.
"""

from datetime import datetime

from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

from extensions import db

# --------------------------------------------------------------------------
# Shared choice lists.
#
# Defining these as module-level constants (instead of hardcoding strings
# all over routes/templates) means there is exactly ONE place to add a new
# status or priority level in the future.
# --------------------------------------------------------------------------

STATUS_CHOICES = [
    "Pending",
    "Assigned",
    "Rescue Team Dispatched",
    "Animal Rescued",
    "Closed",
]

PRIORITY_CHOICES = ["Low", "Medium", "High", "Critical"]

CONDITION_CHOICES = [
    "Injured",
    "Trapped",
    "Orphaned",
    "Sick",
    "Endangered Species Sighting",
    "Dead",
    "Other",
]

# Bootstrap badge color classes keyed by status/priority, used by both
# templates and the dashboard so the color scheme stays consistent
# everywhere the value is displayed.
STATUS_BADGE_COLORS = {
    "Pending": "secondary",
    "Assigned": "info",
    "Rescue Team Dispatched": "primary",
    "Animal Rescued": "success",
    "Closed": "dark",
}

PRIORITY_BADGE_COLORS = {
    "Low": "success",
    "Medium": "warning",
    "High": "orange",
    "Critical": "danger",
}


class RescueRequest(db.Model):
    """A single wildlife rescue report submitted by a citizen."""

    __tablename__ = "rescue_requests"

    id = db.Column(db.Integer, primary_key=True)

    # --- Animal details -----------------------------------------------
    animal_name = db.Column(db.String(100), nullable=False)
    species = db.Column(db.String(100), nullable=False)
    condition = db.Column(db.String(50), nullable=False, default="Other")

    # --- Location details ----------------------------------------------
    location = db.Column(db.String(200), nullable=False)
    district = db.Column(db.String(100), nullable=False)
    latitude = db.Column(db.Float, nullable=True)
    longitude = db.Column(db.Float, nullable=True)

    # --- Reporter (citizen) details -------------------------------------
    reporter_name = db.Column(db.String(100), nullable=False)
    phone_number = db.Column(db.String(15), nullable=False)

    # --- Case details -----------------------------------------------------
    priority = db.Column(db.String(20), nullable=False, default="Medium")
    description = db.Column(db.Text, nullable=False)
    photo_url = db.Column(db.String(300), nullable=True)
    status = db.Column(db.String(30), nullable=False, default="Pending")

    # --- Timestamps ----------------------------------------------------
    created_date = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_date = db.Column(
        db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )

    def __repr__(self):
        return f"<RescueRequest #{self.id} {self.animal_name} ({self.status})>"

    # ----------------------------------------------------------------
    # Small convenience helpers used by templates so Jinja doesn't need
    # to reach into the STATUS_BADGE_COLORS dict directly.
    # ----------------------------------------------------------------
    @property
    def status_color(self):
        """Bootstrap color name matching this request's current status."""
        return STATUS_BADGE_COLORS.get(self.status, "secondary")

    @property
    def priority_color(self):
        """Bootstrap color name matching this request's priority level."""
        return PRIORITY_BADGE_COLORS.get(self.priority, "secondary")

    @property
    def is_critical(self):
        """True if this request is flagged as Critical priority."""
        return self.priority == "Critical"

    @property
    def is_open(self):
        """True if the request has not yet reached a final state."""
        return self.status not in ("Animal Rescued", "Closed")

    def to_dict(self):
        """Serialize this request to a plain dict (handy for JSON/API use)."""
        return {
            "id": self.id,
            "animal_name": self.animal_name,
            "species": self.species,
            "condition": self.condition,
            "location": self.location,
            "district": self.district,
            "latitude": self.latitude,
            "longitude": self.longitude,
            "reporter_name": self.reporter_name,
            "phone_number": self.phone_number,
            "priority": self.priority,
            "description": self.description,
            "photo_url": self.photo_url,
            "status": self.status,
            "created_date": self.created_date.isoformat() if self.created_date else None,
            "updated_date": self.updated_date.isoformat() if self.updated_date else None,
        }


class Admin(UserMixin, db.Model):
    """
    A wildlife rescue officer / administrator account.

    Inherits from Flask-Login's UserMixin, which provides the
    is_authenticated / is_active / is_anonymous / get_id() properties that
    Flask-Login needs to manage the login session for us.
    """

    __tablename__ = "admins"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False, index=True)
    full_name = db.Column(db.String(100), nullable=False, default="Wildlife Rescue Officer")
    password_hash = db.Column(db.String(255), nullable=False)
    created_date = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    def set_password(self, raw_password):
        """Hash and store a new password. Plain-text passwords are NEVER stored."""
        self.password_hash = generate_password_hash(raw_password)

    def check_password(self, raw_password):
        """Verify a plain-text password against the stored hash."""
        return check_password_hash(self.password_hash, raw_password)

    def __repr__(self):
        return f"<Admin {self.username}>"
