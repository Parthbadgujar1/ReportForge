"""Auth routes: register, login, logout."""
from flask import Blueprint, request, render_template, redirect, url_for, flash, session
from src.auth import (
    register_user, authenticate_user, login_user, logout_user,
    is_authenticated,
)
from src import models
from src.utils.rbac import login_required

bp = Blueprint("auth", __name__, url_prefix="/auth")


@bp.route("/register", methods=["GET", "POST"])
def register():
    if is_authenticated():
        return redirect(url_for("student.dashboard"))
    if request.method == "POST":
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")
        role = request.form.get("role", "student")
        ok, msg = register_user(email, password, role)
        flash(msg, "success" if ok else "error")
        if ok:
            return redirect(url_for("auth.login"))
    return render_template("auth/register.html")


@bp.route("/login", methods=["GET", "POST"])
def login():
    if is_authenticated():
        role = session.get("role")
        if role == "admin":
            return redirect(url_for("admin.dashboard"))
        return redirect(url_for("student.dashboard"))
    if request.method == "POST":
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")
        user, msg = authenticate_user(email, password)
        if user:
            login_user(user)
            flash(f"Welcome back, {user['email']}", "success")
            if user["role"] == "admin":
                return redirect(url_for("admin.dashboard"))
            return redirect(url_for("student.dashboard"))
        flash(msg, "error")
    return render_template("auth/login.html")


@bp.route("/logout")
@login_required
def logout():
    logout_user()
    flash("Signed out successfully.", "info")
    return redirect(url_for("auth.login"))
