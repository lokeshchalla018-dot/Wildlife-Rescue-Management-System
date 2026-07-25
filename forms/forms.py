"""
forms/forms.py
---------------
Flask-WTF form definitions for the Wildlife Rescue Request Management System.

Every form here runs SERVER-SIDE validation (never trust the browser alone).
Flask-WTF also automatically injects a CSRF token into every form, which
protects every POST endpoint in this app from cross-site request forgery.
"""

from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed
from wtforms import (
    StringField,
    TextAreaField,
    SelectField,
    FloatField,
    PasswordField,
    BooleanField,
    SubmitField,
)
from wtforms.validators import (
    DataRequired,
    Length,
    Regexp,
    Optional,
    NumberRange,
    ValidationError,
)

from models.models import STATUS_CHOICES, PRIORITY_CHOICES, CONDITION_CHOICES


def _digits_only(form, field):
    """Custom validator: field must contain ONLY digits (no +, -, spaces)."""
    if field.data and not field.data.isdigit():
        raise ValidationError("Phone number must contain digits only (no spaces or symbols).")


class RescueReportForm(FlaskForm):
    """Public-facing form used by citizens to report a wildlife rescue case."""

    animal_name = StringField(
        "Animal Name",
        validators=[
            DataRequired(message="Animal name is required."),
            Length(min=2, max=100, message="Animal name must be between 2 and 100 characters."),
        ],
        render_kw={"placeholder": "e.g. Spotted Deer, Peacock, Leopard cub"},
    )

    species = StringField(
        "Species",
        validators=[
            DataRequired(message="Species is required."),
            Length(min=2, max=100, message="Species must be between 2 and 100 characters."),
        ],
        render_kw={"placeholder": "e.g. Axis axis, Pavo cristatus"},
    )

    condition = SelectField(
        "Animal Condition",
        choices=[(c, c) for c in CONDITION_CHOICES],
        validators=[DataRequired(message="Please select the animal's condition.")],
    )

    priority = SelectField(
        "Priority",
        choices=[(p, p) for p in PRIORITY_CHOICES],
        default="Medium",
        validators=[DataRequired(message="Please select a priority level.")],
    )

    location = StringField(
        "Location / Landmark",
        validators=[
            DataRequired(message="Location is required."),
            Length(min=3, max=200, message="Location must be between 3 and 200 characters."),
        ],
        render_kw={"placeholder": "e.g. Near Ganga Bridge, Sector 12"},
    )

    district = StringField(
        "District",
        validators=[
            DataRequired(message="District is required."),
            Length(min=2, max=100, message="District must be between 2 and 100 characters."),
        ],
        render_kw={"placeholder": "e.g. Visakhapatnam"},
    )

    latitude = FloatField(
        "Latitude (optional)",
        validators=[Optional(), NumberRange(min=-90, max=90, message="Latitude must be between -90 and 90.")],
    )

    longitude = FloatField(
        "Longitude (optional)",
        validators=[Optional(), NumberRange(min=-180, max=180, message="Longitude must be between -180 and 180.")],
    )

    reporter_name = StringField(
        "Your Name",
        validators=[
            DataRequired(message="Your name is required."),
            Length(min=2, max=100, message="Name must be between 2 and 100 characters."),
        ],
        render_kw={"placeholder": "e.g. Ramesh Kumar"},
    )

    phone_number = StringField(
        "Phone Number",
        validators=[
            DataRequired(message="Phone number is required."),
            Length(min=10, max=15, message="Phone number must be between 10 and 15 digits."),
            Regexp(r"^\d+$", message="Phone number must contain digits only."),
        ],
        render_kw={"placeholder": "e.g. 9876543210"},
    )

    description = TextAreaField(
        "Description",
        validators=[
            DataRequired(message="Please describe the situation."),
            Length(min=20, max=2000, message="Description must be at least 20 characters long."),
        ],
        render_kw={"rows": 5, "placeholder": "Describe the animal's condition, exact location details, and any danger involved..."},
    )

    photo = FileField(
        "Upload a Photo (optional)",
        validators=[FileAllowed(["jpg", "jpeg", "png", "gif", "webp"], "Images only (jpg, png, gif, webp).")],
    )

    photo_url = StringField(
        "Or Paste a Photo URL (optional)",
        validators=[Optional(), Length(max=300)],
        render_kw={"placeholder": "https://example.com/photo.jpg"},
    )

    submit = SubmitField("Submit Rescue Report")


class AdminLoginForm(FlaskForm):
    """Login form used by wildlife rescue officers to access the admin panel."""

    username = StringField(
        "Username",
        validators=[DataRequired(message="Username is required.")],
        render_kw={"placeholder": "Enter your username", "autofocus": True},
    )

    password = PasswordField(
        "Password",
        validators=[DataRequired(message="Password is required.")],
        render_kw={"placeholder": "Enter your password"},
    )

    remember_me = BooleanField("Remember Me", default=False)

    submit = SubmitField("Log In")


class UpdateStatusForm(FlaskForm):
    """Inline form used by an admin to change a rescue request's status."""

    status = SelectField(
        "Status",
        choices=[(s, s) for s in STATUS_CHOICES],
        validators=[DataRequired()],
    )
    submit = SubmitField("Update Status")


class UpdatePriorityForm(FlaskForm):
    """Inline form used by an admin to change a rescue request's priority."""

    priority = SelectField(
        "Priority",
        choices=[(p, p) for p in PRIORITY_CHOICES],
        validators=[DataRequired()],
    )
    submit = SubmitField("Update Priority")


class SearchForm(FlaskForm):
    """
    Search / filter form used on the public 'View Rescue Requests' page.

    All fields are optional - an empty search simply returns every request.
    Uses GET so search results are shareable/bookmarkable via the URL.
    """

    class Meta:
        # Search is a read-only GET operation, so it does not need (and
        # should not require) a CSRF token.
        csrf = False

    keyword = StringField(
        "Search",
        validators=[Optional(), Length(max=150)],
        render_kw={"placeholder": "Search by animal, species, reporter or location..."},
    )

    district = StringField("District", validators=[Optional(), Length(max=100)])

    status = SelectField(
        "Status",
        choices=[("", "All Statuses")] + [(s, s) for s in STATUS_CHOICES],
        validators=[Optional()],
    )

    priority = SelectField(
        "Priority",
        choices=[("", "All Priorities")] + [(p, p) for p in PRIORITY_CHOICES],
        validators=[Optional()],
    )

    submit = SubmitField("Search")
