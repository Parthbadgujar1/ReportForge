"""Admin routes: dashboard, API keys, users, activity monitoring."""
from flask import Blueprint, request, render_template, redirect, url_for, flash, abort, jsonify
from bson import ObjectId
from src import models
from src.auth import is_authenticated, is_admin, current_user, logout_user
from src.utils.rbac import admin_required, login_required
from src.services.ai_service import encrypt_key, test_key, decrypt_key

bp = Blueprint("admin", __name__, url_prefix="/admin")


@bp.route("/dashboard")
@login_required
@admin_required
def dashboard():
    user = current_user()
    users = models.list_users()
    projects = models.list_all_projects()
    activities = models.get_recent_activities(50)
    api_keys = models.list_admin_api_keys()
    return render_template(
        "admin/dashboard.html",
        user=user, users=users, projects=projects,
        activities=activities, api_keys=api_keys,
    )


@bp.route("/users")
@login_required
@admin_required
def users():
    user = current_user()
    all_users = models.list_users()
    return render_template("admin/users.html", user=user, users=all_users)


@bp.route("/activities")
@login_required
@admin_required
def activities():
    user = current_user()
    logs = models.get_recent_activities(200)
    return render_template("admin/activities.html", user=user, logs=logs)


@bp.route("/api-keys", methods=["GET", "POST"])
@login_required
@admin_required
def api_keys():
    user = current_user()
    if request.method == "POST":
        provider = request.form.get("provider", "").strip()
        name = request.form.get("name", "").strip()
        key = request.form.get("key", "").strip()
        model = request.form.get("model", "").strip()
        custom_model = request.form.get("custom-model", "").strip()
        base_url = request.form.get("base_url", "").strip()
        # If "Custom model name" was selected, use the custom input value
        if model == "custom":
            model = custom_model
        if not provider or not key or not model:
            flash("Provider, API key, and model name are required.", "error")
        else:
            encrypted = encrypt_key(key)
            models.add_admin_api_key(provider, name, encrypted, model, str(user["_id"]), base_url)
            models.log_activity(str(user["_id"]), user["email"], "add_api_key", provider)
            flash(f"API key '{name}' added successfully.", "success")
        return redirect(url_for("admin.api_keys"))
    keys = models.list_admin_api_keys()
    return render_template("admin/api_keys.html", user=user, keys=keys)


@bp.route("/api-keys/test", methods=["POST"])
@login_required
@admin_required
def test_api_key():
    """Test whether a single API key is reachable."""
    data = request.get_json(silent=True) or {}
    provider = data.get("provider", "").strip()
    key = data.get("key", "").strip()
    model = data.get("model", "").strip()
    base_url = data.get("base_url", "").strip()
    if not provider or not key or not model:
        return jsonify({"ok": False, "message": "Provider, API key, and model are required."})
    ok, message = test_key(provider, key, model, base_url)
    return jsonify({"ok": ok, "message": message})


@bp.route("/api-keys/<key_id>/test", methods=["POST"])
@login_required
@admin_required
def test_existing_api_key(key_id):
    """Test an already-saved admin API key by decrypting it."""
    key_row = models.get_db().api_keys.find_one({"_id": ObjectId(key_id)})
    if not key_row:
        return jsonify({"ok": False, "message": "API key not found."})
    try:
        plain_key = decrypt_key(key_row["key_encrypted"])
    except Exception:
        return jsonify({"ok": False, "message": "Failed to decrypt stored key."})
    ok, message = test_key(
        key_row["provider"], plain_key, key_row["model"], key_row.get("base_url", "")
    )
    return jsonify({"ok": ok, "message": message})


@bp.route("/api-keys/<key_id>/deactivate", methods=["POST"])
@login_required
@admin_required
def deactivate_key(key_id):
    models.deactivate_admin_api_key(key_id)
    models.log_activity(str(current_user()["_id"]), current_user()["email"], "deactivate_api_key", key_id)
    flash("API key deactivated.", "info")
    return redirect(url_for("admin.api_keys"))


@bp.route("/project/<pid>")
@login_required
@admin_required
def view_project(pid):
    project = models.find_project_by_id(pid)
    if not project:
        abort(404)
    sections = models.get_sections(pid)
    user = models.find_user_by_id(project["user_id"])
    return render_template(
        "admin/view_project.html",
        user=current_user(), project=project, sections=sections, owner=user,
    )
