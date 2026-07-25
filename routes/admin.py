"""
routes/admin.py
----------------
Admin-only Blueprint: every route here (except /login) requires an
authenticated wildlife rescue officer, enforced via Flask-Login's
@login_required decorator.

Covers:
- Admin login / logout
- Dashboard with live statistics + Chart.js data
- Manage rescue requests (list, search, filter)
- Update status / priority
- Delete a rescue request
- JSON stats endpoint consumed by dashboard charts
"""

from datetime import datetime, timedelta

from flask import (
    Blueprint,
    render_template,
    redirect,
    url_for,
    flash,
    request,
    jsonify,
)
from flask_login import login_user, logout_user, login_required, current_user
from sqlalchemy import func, or_

from extensions import db
from models import RescueRequest, Admin, STATUS_CHOICES, PRIORITY_CHOICES
from forms import AdminLoginForm, UpdateStatusForm, UpdatePriorityForm

admin_bp = Blueprint("admin", __name__)


@admin_bp.route("/login", methods=["GET", "POST"])
def login():
    """Admin login page. Redirects to the dashboard if already logged in."""
    if current_user.is_authenticated:
        return redirect(url_for("admin.dashboard"))

    form = AdminLoginForm()

    if form.validate_on_submit():
        admin_user = Admin.query.filter_by(username=form.username.data.strip()).first()

        if admin_user and admin_user.check_password(form.password.data):
            login_user(admin_user, remember=form.remember_me.data)
            flash(f"Welcome back, {admin_user.full_name}!", "success")

            next_page = request.args.get("next")
            return redirect(next_page or url_for("admin.dashboard"))

        flash("Invalid username or password. Please try again.", "danger")

    return render_template("admin/login.html", form=form)


@admin_bp.route("/logout")
@login_required
def logout():
    """Log the current admin out and return to the login page."""
    logout_user()
    flash("You have been logged out successfully.", "info")
    return redirect(url_for("admin.login"))


@admin_bp.route("/dashboard")
@login_required
def dashboard():
    """
    Admin dashboard: headline statistics + data for Chart.js visualizations.

    All numbers are computed fresh from the database on every page load,
    so the dashboard always reflects the current state of the data
    (satisfies the "auto-update after DB changes" requirement without
    needing any extra caching layer).
    """
    today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)

    total_reports = RescueRequest.query.count()
    pending_reports = RescueRequest.query.filter_by(status="Pending").count()
    completed_reports = RescueRequest.query.filter_by(status="Animal Rescued").count()
    critical_reports = RescueRequest.query.filter_by(priority="Critical").count()
    todays_reports = RescueRequest.query.filter(RescueRequest.created_date >= today_start).count()

    stats = {
        "total": total_reports,
        "pending": pending_reports,
        "completed": completed_reports,
        "critical": critical_reports,
        "today": todays_reports,
    }

    recent_requests = (
        RescueRequest.query.order_by(RescueRequest.created_date.desc()).limit(5).all()
    )

    return render_template("admin/dashboard.html", stats=stats, recent_requests=recent_requests)


@admin_bp.route("/api/stats")
@login_required
def stats_api():
    """
    JSON endpoint that feeds the dashboard's Chart.js visualizations.

    Returns:
        - status_labels/status_values  -> for the Pie chart (requests by status)
        - priority_labels/priority_values -> for the Bar chart (requests by priority)
        - trend_labels/trend_values -> for the Line chart (last 7 days of reports)
    """
    # --- Pie chart: count of requests grouped by status ------------------
    status_counts = dict(
        db.session.query(RescueRequest.status, func.count(RescueRequest.id))
        .group_by(RescueRequest.status)
        .all()
    )
    status_labels = STATUS_CHOICES
    status_values = [status_counts.get(s, 0) for s in status_labels]

    # --- Bar chart: count of requests grouped by priority -----------------
    priority_counts = dict(
        db.session.query(RescueRequest.priority, func.count(RescueRequest.id))
        .group_by(RescueRequest.priority)
        .all()
    )
    priority_labels = PRIORITY_CHOICES
    priority_values = [priority_counts.get(p, 0) for p in priority_labels]

    # --- Line chart: number of new reports for each of the last 7 days ----
    trend_labels = []
    trend_values = []
    today = datetime.utcnow().date()

    for days_ago in range(6, -1, -1):
        day = today - timedelta(days=days_ago)
        start_dt = datetime(day.year, day.month, day.day)
        end_dt = start_dt + timedelta(days=1)

        count_for_day = RescueRequest.query.filter(
            RescueRequest.created_date >= start_dt, RescueRequest.created_date < end_dt
        ).count()

        trend_labels.append(day.strftime("%b %d"))
        trend_values.append(count_for_day)

    return jsonify(
        {
            "status_labels": status_labels,
            "status_values": status_values,
            "priority_labels": priority_labels,
            "priority_values": priority_values,
            "trend_labels": trend_labels,
            "trend_values": trend_values,
        }
    )


@admin_bp.route("/requests")
@login_required
def manage_requests():
    """List and search all rescue requests with admin management controls."""
    query = RescueRequest.query

    keyword = request.args.get("keyword", "").strip()
    status_filter = request.args.get("status", "").strip()
    priority_filter = request.args.get("priority", "").strip()

    if keyword:
        like_pattern = f"%{keyword}%"
        query = query.filter(
            or_(
                RescueRequest.animal_name.ilike(like_pattern),
                RescueRequest.species.ilike(like_pattern),
                RescueRequest.reporter_name.ilike(like_pattern),
                RescueRequest.district.ilike(like_pattern),
            )
        )

    if status_filter:
        query = query.filter(RescueRequest.status == status_filter)

    if priority_filter:
        query = query.filter(RescueRequest.priority == priority_filter)

    page = request.args.get("page", 1, type=int)
    pagination = query.order_by(RescueRequest.created_date.desc()).paginate(
        page=page, per_page=10, error_out=False
    )

    return render_template(
        "admin/manage_requests.html",
        pagination=pagination,
        requests=pagination.items,
        status_choices=STATUS_CHOICES,
        priority_choices=PRIORITY_CHOICES,
        keyword=keyword,
        status_filter=status_filter,
        priority_filter=priority_filter,
    )


@admin_bp.route("/requests/<int:request_id>/edit", methods=["GET", "POST"])
@login_required
def edit_request(request_id):
    """
    Edit a single rescue request: update its status and/or priority.

    Two small forms (status + priority) are rendered on one page so an
    officer can update either value independently without a full edit form.
    """
    rescue_request = RescueRequest.query.get_or_404(request_id)

    status_form = UpdateStatusForm(prefix="status_form")
    priority_form = UpdatePriorityForm(prefix="priority_form")

    if request.method == "GET":
        status_form.status.data = rescue_request.status
        priority_form.priority.data = rescue_request.priority

    if status_form.submit.data and status_form.validate_on_submit():
        rescue_request.status = status_form.status.data
        db.session.commit()
        flash(f"Status for Request #{rescue_request.id} updated to '{rescue_request.status}'.", "success")
        return redirect(url_for("admin.edit_request", request_id=rescue_request.id))

    if priority_form.submit.data and priority_form.validate_on_submit():
        rescue_request.priority = priority_form.priority.data
        db.session.commit()
        flash(f"Priority for Request #{rescue_request.id} updated to '{rescue_request.priority}'.", "success")
        return redirect(url_for("admin.edit_request", request_id=rescue_request.id))

    return render_template(
        "admin/edit_request.html",
        req=rescue_request,
        status_form=status_form,
        priority_form=priority_form,
    )


@admin_bp.route("/requests/<int:request_id>/delete", methods=["POST"])
@login_required
def delete_request(request_id):
    """Permanently delete a rescue request from the database."""
    rescue_request = RescueRequest.query.get_or_404(request_id)
    animal_name = rescue_request.animal_name

    db.session.delete(rescue_request)
    db.session.commit()

    flash(f"Rescue request for '{animal_name}' (#{request_id}) has been deleted.", "info")
    return redirect(url_for("admin.manage_requests"))
