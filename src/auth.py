"""Authentication: registration, login, password hashing, session helpers."""
import bcrypt
from flask import session, redirect, url_for, flash, request
from . import models


def hash_password(password: str) -> str:
    """Hash a plaintext password using bcrypt."""
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def check_password(password: str, hashed: str) -> bool:
    """Check plaintext password against bcrypt hash."""
    return bcrypt.checkpw(password.encode("utf-8"), hashed.encode("utf-8"))


def register_user(email, password, role="student"):
    """Register a new user. Returns (success, message)."""
    email = email.strip().lower()
    if models.find_user_by_email(email):
        return False, "Email already registered."
    if len(password) < 8:
        return False, "Password must be at least 8 characters."
    pw_hash = hash_password(password)
    models.create_user(email, pw_hash, role)
    return True, "Account created successfully. Please sign in."


def authenticate_user(email, password):
    """Authenticate user. Returns (user_dict_or_None, message)."""
    email = email.strip().lower()
    user = models.find_user_by_email(email)
    if not user:
        return None, "Invalid email or password."
    if not check_password(password, user["password_hash"]):
        return None, "Invalid email or password."
    if not user.get("is_active", True):
        return None, "Account is deactivated. Contact admin."
    return user, None


def login_user(user):
    """Set session variables for a logged-in user."""
    session.clear()
    session["uid"] = str(user["_id"])
    session["email"] = user["email"]
    session["role"] = user["role"]
    models.update_last_login(user["_id"])
    models.log_activity(str(user["_id"]), user["email"], "login", request.remote_addr or "")


def logout_user():
    email = session.get("email")
    uid = session.get("uid")
    if uid and email:
        models.log_activity(uid, email, "logout", request.remote_addr or "")
    session.clear()


def current_user():
    """Return the logged-in user dict from DB, or None."""
    uid = session.get("uid")
    if not uid:
        return None
    return models.find_user_by_id(uid)


def is_authenticated():
    return "uid" in session


def is_admin():
    return session.get("role") == "admin"


def is_student():
    return session.get("role") == "student"


def is_guide():
    return session.get("role") == "guide"
