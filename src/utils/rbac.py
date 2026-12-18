"""Role-Based Access Control decorators."""
from functools import wraps
from flask import abort, flash, redirect, url_for, session
from ..auth import is_authenticated, is_admin, is_student, is_guide


def login_required(view_fn):
    @wraps(view_fn)
    def wrapped(*args, **kwargs):
        if not is_authenticated():
            flash("Please sign in to continue.", "warning")
            return redirect(url_for("auth.login"))
        return view_fn(*args, **kwargs)
    return wrapped


def admin_required(view_fn):
    @wraps(view_fn)
    def wrapped(*args, **kwargs):
        if not is_authenticated():
            flash("Please sign in to continue.", "warning")
            return redirect(url_for("auth.login"))
        if not is_admin():
            abort(403)  # Forbidden
        return view_fn(*args, **kwargs)
    return wrapped


def student_required(view_fn):
    @wraps(view_fn)
    def wrapped(*args, **kwargs):
        if not is_authenticated():
            flash("Please sign in to continue.", "warning")
            return redirect(url_for("auth.login"))
        if not is_student():
            abort(403)
        return view_fn(*args, **kwargs)
    return wrapped


def guide_required(view_fn):
    @wraps(view_fn)
    def wrapped(*args, **kwargs):
        if not is_authenticated():
            flash("Please sign in to continue.", "warning")
            return redirect(url_for("auth.login"))
        if not is_guide():
            abort(403)
        return view_fn(*args, **kwargs)
    return wrapped


def admin_or_guide_required(view_fn):
    @wraps(view_fn)
    def wrapped(*args, **kwargs):
        if not is_authenticated():
            flash("Please sign in to continue.", "warning")
            return redirect(url_for("auth.login"))
        if session.get("role") not in ("admin", "guide"):
            abort(403)
        return view_fn(*args, **kwargs)
    return wrapped
