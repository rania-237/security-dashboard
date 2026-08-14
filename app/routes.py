from functools import wraps
from datetime import datetime, timezone, timedelta

from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user
from sqlalchemy import func

from app import db, limiter
from app.models import User, LoginLog


main = Blueprint("main", __name__)


def admin_required(f):

    @wraps(f)
    @login_required
    def decorated_function(*args, **kwargs):

        if current_user.role != "admin":
            flash(
                "Access denied. Administrator privileges required.",
                "danger"
            )

            return redirect(url_for("main.dashboard"))

        return f(*args, **kwargs)

    return decorated_function


@main.route("/")
def index():
    return redirect(url_for("main.login"))


@main.route("/login", methods=["GET", "POST"])
@limiter.limit("5 per minute", methods=["POST"])
def login():

    # If already logged in, go directly to dashboard
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard"))

    if request.method == "POST":

        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        # Input validation
        if not username or not password:
            flash(
                "Username and password are required.",
                "danger"
            )
            return render_template("login.html")

        if len(username) > 80:
            flash(
                "Username is too long.",
                "danger"
            )
            return render_template("login.html")

        if len(password) > 128:
            flash(
                "Password is too long.",
                "danger"
            )
            return render_template("login.html")

        # Find user
        user = User.query.filter_by(username=username).first()

        # Information about login attempt
        ip_address = request.remote_addr
        user_agent = request.headers.get("User-Agent")

        # Successful login
        if user and user.check_password(password):

            login_log = LoginLog(
                user_id=user.id,
                username_attempted=username,
                success=True,
                ip_address=ip_address,
                user_agent=user_agent
            )

            db.session.add(login_log)
            db.session.commit()

            login_user(user)

            return redirect(url_for("main.dashboard"))

        # Failed login
        login_log = LoginLog(
            user_id=user.id if user else None,
            username_attempted=username,
            success=False,
            ip_address=ip_address,
            user_agent=user_agent
        )

        db.session.add(login_log)
        db.session.commit()

        flash(
            "Identifiants incorrects.",
            "danger"
        )

    return render_template("login.html")


@main.route("/dashboard")
@login_required
def dashboard():

    # Total login attempts
    total_attempts = LoginLog.query.count()

    # Successful logins
    successful_logins = LoginLog.query.filter_by(
        success=True
    ).count()

    # Failed logins
    failed_logins = LoginLog.query.filter_by(
        success=False
    ).count()

    # Failure rate
    if total_attempts > 0:
        failure_rate = round(
            (failed_logins / total_attempts) * 100,
            2
        )
    else:
        failure_rate = 0

    # Recent 10 login attempts
    recent_logins = LoginLog.query.order_by(
        LoginLog.timestamp.desc()
    ).limit(10).all()

    # Login attempts over time
    login_logs = LoginLog.query.order_by(
        LoginLog.timestamp.asc()
    ).all()

    chart_labels = [
        log.timestamp.strftime("%H:%M:%S")
        for log in login_logs
    ]

    chart_success = [
        1 if log.success else 0
        for log in login_logs
    ]

    chart_failed = [
        0 if log.success else 1
        for log in login_logs
    ]

    # Failed attempts in the last 24 hours
    last_24_hours = datetime.now(timezone.utc) - timedelta(hours=24)

    failed_last_24h = LoginLog.query.filter(
        LoginLog.success == False,
        LoginLog.timestamp >= last_24_hours
    ).count()

    # Number of unique IP addresses
    unique_ips = db.session.query(
        LoginLog.ip_address
    ).filter(
        LoginLog.ip_address.isnot(None)
    ).distinct().count()

    # Detect suspicious IP addresses
    # Rule: 5 or more failed attempts in the last 10 minutes
    last_10_minutes = datetime.now(timezone.utc) - timedelta(minutes=10)

    suspicious_logs = LoginLog.query.filter(
        LoginLog.success == False,
        LoginLog.timestamp >= last_10_minutes,
        LoginLog.ip_address.isnot(None)
    ).all()

    ip_attempts = {}

    for log in suspicious_logs:

        ip = log.ip_address

        if ip not in ip_attempts:
            ip_attempts[ip] = 0

        ip_attempts[ip] += 1

    suspicious_ips = [
        {
            "ip": ip,
            "attempts": attempts
        }
        for ip, attempts in ip_attempts.items()
        if attempts >= 5
    ]

    # Top IP addresses by number of login attempts
    top_ips = (
        db.session.query(
            LoginLog.ip_address,
            func.count(LoginLog.id).label("attempt_count")
        )
        .filter(LoginLog.ip_address.isnot(None))
        .group_by(LoginLog.ip_address)
        .order_by(func.count(LoginLog.id).desc())
        .limit(10)
        .all()
    )

    return render_template(
        "dashboard.html",
        user=current_user,
        total_attempts=total_attempts,
        successful_logins=successful_logins,
        failed_logins=failed_logins,
        failure_rate=failure_rate,
        failed_last_24h=failed_last_24h,
        unique_ips=unique_ips,
        suspicious_ips=suspicious_ips,
        recent_logins=recent_logins,
        chart_labels=chart_labels,
        chart_success=chart_success,
        chart_failed=chart_failed,
        top_ips=top_ips
    )


@main.route("/logs")
@admin_required
def logs():

    # Start with all login attempts
    query = LoginLog.query

    # Filter by status
    status = request.args.get("status", "")

    if status == "success":
        query = query.filter_by(success=True)

    elif status == "failed":
        query = query.filter_by(success=False)

    # Filter by username
    username = request.args.get(
        "username",
        ""
    ).strip()

    if username:
        query = query.filter(
            LoginLog.username_attempted.ilike(
                f"%{username}%"
            )
        )

    # Filter by IP address
    ip_address = request.args.get(
        "ip",
        ""
    ).strip()

    if ip_address:
        query = query.filter(
            LoginLog.ip_address.ilike(
                f"%{ip_address}%"
            )
        )

    # Most recent attempts first
    logs = query.order_by(
        LoginLog.timestamp.desc()
    ).all()

    return render_template(
        "logs.html",
        logs=logs,
        status=status,
        username=username,
        ip_address=ip_address
    )


@main.route("/logout")
@login_required
def logout():

    logout_user()

    return redirect(
        url_for("main.login")
    )


@main.route("/api/stats")
@login_required
def api_stats():

    # Total login attempts
    total_attempts = LoginLog.query.count()

    # Successful logins
    successful_logins = LoginLog.query.filter_by(
        success=True
    ).count()

    # Failed logins
    failed_logins = LoginLog.query.filter_by(
        success=False
    ).count()

    # Failure rate
    if total_attempts > 0:
        failure_rate = round(
            (failed_logins / total_attempts) * 100,
            2
        )
    else:
        failure_rate = 0

    # Unique IP addresses
    unique_ips = db.session.query(
        LoginLog.ip_address
    ).filter(
        LoginLog.ip_address.isnot(None)
    ).distinct().count()

    # Failed attempts in the last 24 hours
    last_24_hours = datetime.now(timezone.utc) - timedelta(hours=24)

    failed_last_24h = LoginLog.query.filter(
        LoginLog.success == False,
        LoginLog.timestamp >= last_24_hours
    ).count()

    return {
        "total_attempts": total_attempts,
        "successful_logins": successful_logins,
        "failed_logins": failed_logins,
        "failure_rate": failure_rate,
        "unique_ips": unique_ips,
        "failed_last_24h": failed_last_24h
    }


@main.app_errorhandler(429)
def too_many_requests(error):

    return render_template(
        "rate_limit.html"
    ), 429