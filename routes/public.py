"""
routes/public.py
-----------------
Public-facing Blueprint: routes any citizen can access without logging in.

Covers:
- Home page
- About page
- Report a rescue (create)
- View / search / filter rescue requests (read)
- Single request detail page
"""

import os
import uuid

from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    current_app,
)
from werkzeug.utils import secure_filename
from sqlalchemy import or_

from extensions import db
from models import RescueRequest, STATUS_CHOICES, PRIORITY_CHOICES
from forms import RescueReportForm, SearchForm

public_bp = Blueprint("public", __name__)


def _allowed_file(filename):
    """Check a filename's extension against the configured whitelist."""
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in current_app.config["ALLOWED_EXTENSIONS"]
    )


def _save_uploaded_photo(file_storage):
    """
    Save an uploaded photo to static/uploads with a unique, safe filename.

    Returns the relative URL path to store in RescueRequest.photo_url, or
    None if no valid file was provided.
    """
    if not file_storage or not file_storage.filename:
        return None

    if not _allowed_file(file_storage.filename):
        return None

    # Prefix with a UUID so two citizens uploading "photo.jpg" never collide.
    safe_name = secure_filename(file_storage.filename)
    unique_name = f"{uuid.uuid4().hex}_{safe_name}"
    save_path = os.path.join(current_app.config["UPLOAD_FOLDER"], unique_name)
    file_storage.save(save_path)

    return f"uploads/{unique_name}"


@public_bp.route("/")
def home():
    """Landing page: hero section, quick stats, and how-it-works overview."""
    total_requests = RescueRequest.query.count()
    rescued_count = RescueRequest.query.filter_by(status="Animal Rescued").count()
    pending_count = RescueRequest.query.filter_by(status="Pending").count()
    critical_count = RescueRequest.query.filter_by(priority="Critical").count()

    recent_requests = (
        RescueRequest.query.order_by(RescueRequest.created_date.desc()).limit(3).all()
    )

    stats = {
        "total": total_requests,
        "rescued": rescued_count,
        "pending": pending_count,
        "critical": critical_count,
    }

    return render_template("public/home.html", stats=stats, recent_requests=recent_requests)


@public_bp.route("/about")
def about():
    """Static About page describing the portal's mission and workflow."""
    return render_template("public/about.html")


@public_bp.route("/report", methods=["GET", "POST"])
def report_rescue():
    """Public form for citizens to report an injured/trapped/orphaned animal."""
    form = RescueReportForm()

    if form.validate_on_submit():
        # Prefer an uploaded file; fall back to a pasted photo URL if given.
        photo_url = _save_uploaded_photo(form.photo.data)
        if not photo_url and form.photo_url.data:
            photo_url = form.photo_url.data.strip()

        new_request = RescueRequest(
            animal_name=form.animal_name.data.strip(),
            species=form.species.data.strip(),
            condition=form.condition.data,
            priority=form.priority.data,
            location=form.location.data.strip(),
            district=form.district.data.strip(),
            latitude=form.latitude.data,
            longitude=form.longitude.data,
            reporter_name=form.reporter_name.data.strip(),
            phone_number=form.phone_number.data.strip(),
            description=form.description.data.strip(),
            photo_url=photo_url,
            status="Pending",
        )

        db.session.add(new_request)
        db.session.commit()

        flash(
            f"Thank you, {new_request.reporter_name}! Your rescue report "
            f"(Request #{new_request.id}) has been submitted successfully. "
            f"Our team will respond shortly.",
            "success",
        )
        return redirect(url_for("public.request_detail", request_id=new_request.id))

    return render_template("public/report.html", form=form)


@public_bp.route("/requests")
def view_requests():
    """
    View, search, and filter all rescue requests.

    Uses request.args (GET parameters) so search results can be bookmarked
    and shared as a URL, e.g. /requests?keyword=deer&status=Pending
    """
    form = SearchForm(request.args, meta={"csrf": False})

    query = RescueRequest.query

    keyword = request.args.get("keyword", "").strip()
    district = request.args.get("district", "").strip()
    status_filter = request.args.get("status", "").strip()
    priority_filter = request.args.get("priority", "").strip()

    if keyword:
        like_pattern = f"%{keyword}%"
        query = query.filter(
            or_(
                RescueRequest.animal_name.ilike(like_pattern),
                RescueRequest.species.ilike(like_pattern),
                RescueRequest.reporter_name.ilike(like_pattern),
                RescueRequest.location.ilike(like_pattern),
            )
        )

    if district:
        query = query.filter(RescueRequest.district.ilike(f"%{district}%"))

    if status_filter:
        query = query.filter(RescueRequest.status == status_filter)

    if priority_filter:
        query = query.filter(RescueRequest.priority == priority_filter)

    page = request.args.get("page", 1, type=int)
    per_page = current_app.config["REQUESTS_PER_PAGE"]

    pagination = query.order_by(RescueRequest.created_date.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )

    return render_template(
        "public/view_requests.html",
        form=form,
        pagination=pagination,
        requests=pagination.items,
        status_choices=STATUS_CHOICES,
        priority_choices=PRIORITY_CHOICES,
    )


@public_bp.route("/requests/<int:request_id>")
def request_detail(request_id):
    """Detail page for a single rescue request."""
    rescue_request = RescueRequest.query.get_or_404(request_id)
    return render_template("public/request_detail.html", req=rescue_request)
