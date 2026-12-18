"""Student routes: dashboard, projects, API keys."""
from flask import Blueprint, request, render_template, redirect, url_for, flash, abort, jsonify
from bson import ObjectId
from src import models
from src.auth import is_authenticated, current_user, logout_user
from src.utils.rbac import login_required, student_required
from src.services.ai_service import encrypt_key, test_key, decrypt_key

bp = Blueprint("student", __name__, url_prefix="/student")


@bp.route("/dashboard")
@login_required
@student_required
def dashboard():
    user = current_user()
    projects = models.list_projects_for_user(str(user["_id"]))
    personal_key = models.get_student_active_key(str(user["_id"]))
    return render_template(
        "student/dashboard.html",
        user=user, projects=projects, personal_key=personal_key,
    )


@bp.route("/api-keys", methods=["GET", "POST"])
@login_required
@student_required
def api_keys():
    user = current_user()
    if request.method == "POST":
        provider = request.form.get("provider", "").strip()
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
            models.add_student_api_key(str(user["_id"]), provider, encrypted, model, base_url)
            flash(f"API key for {provider} connected successfully.", "success")
        return redirect(url_for("student.api_keys"))
    keys = models.list_student_api_keys(str(user["_id"]))
    return render_template("student/api_keys.html", user=user, keys=keys)


@bp.route("/api-keys/test", methods=["POST"])
@login_required
@student_required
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
@student_required
def test_existing_api_key(key_id):
    """Test an already-saved student API key by decrypting it."""
    key_row = models.get_db().student_api_keys.find_one({
        "_id": ObjectId(key_id), "user_id": ObjectId(str(current_user()["_id"]))
    })
    if not key_row:
        return jsonify({"ok": False, "message": "API key not found or not yours."})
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
@student_required
def deactivate_key(key_id):
    models.deactivate_student_api_key(key_id, str(current_user()["_id"]))
    flash("Personal API key deactivated.", "info")
    return redirect(url_for("student.api_keys"))
