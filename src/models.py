"""MongoDB document schemas and helpers for ReportForge."""
from datetime import datetime, timezone
from bson import ObjectId
from flask import current_app
from pymongo import MongoClient, ASCENDING

_client = None
_db = None


def get_db():
    """Get or create the MongoDB database connection."""
    global _client, _db
    if _db is None:
        _client = MongoClient(current_app.config["MONGO_URI"])
        _db = _client[current_app.config["DB_NAME"]]
        _ensure_indexes(_db)
    return _db


def _ensure_indexes(db):
    """Create indexes for performance and uniqueness."""
    db.users.create_index("email", unique=True)
    db.projects.create_index("user_id")
    db.projects.create_index("created_at")
    db.chat_messages.create_index("project_id")
    db.activity_logs.create_index("user_id")
    db.activity_logs.create_index("timestamp")
    db.student_api_keys.create_index("user_id")
    db.api_keys.create_index("provider")


def now_utc():
    return datetime.now(timezone.utc)


# ---------------------------------------------------------------------------
# User helpers
# ---------------------------------------------------------------------------
def create_user(email, password_hash, role="student"):
    db = get_db()
    return db.users.insert_one({
        "email": email,
        "password_hash": password_hash,
        "role": role,
        "created_at": now_utc(),
        "last_login": None,
        "is_active": True,
    })


def find_user_by_email(email):
    return get_db().users.find_one({"email": email})


def find_user_by_id(uid):
    return get_db().users.find_one({"_id": ObjectId(uid)})


def update_last_login(uid):
    get_db().users.update_one({"_id": ObjectId(uid)}, {"$set": {"last_login": now_utc()}})


def list_users():
    return list(get_db().users.find({}, {"password_hash": 0}).sort("created_at", -1))


def count_users():
    return get_db().users.count_documents({})


# ---------------------------------------------------------------------------
# API Key helpers (admin-managed sample keys)
# ---------------------------------------------------------------------------
def add_admin_api_key(provider, name, key_encrypted, model, created_by_admin, base_url=""):
    db = get_db()
    return db.api_keys.insert_one({
        "provider": provider,
        "name": name,
        "key_encrypted": key_encrypted,
        "model": model,
        "base_url": base_url,
        "is_active": True,
        "created_by_admin": ObjectId(created_by_admin),
        "created_at": now_utc(),
    })


def list_admin_api_keys():
    return list(get_db().api_keys.find().sort("created_at", -1))


def get_active_admin_api_keys():
    """Return active admin keys ordered by provider preference for fallback."""
    return list(get_db().api_keys.find({"is_active": True}).sort("created_at", 1))


def deactivate_admin_api_key(key_id):
    get_db().api_keys.update_one({"_id": ObjectId(key_id)}, {"$set": {"is_active": False}})


# ---------------------------------------------------------------------------
# Student personal API keys
# ---------------------------------------------------------------------------
def add_student_api_key(user_id, provider, key_encrypted, model, base_url=""):
    db = get_db()
    return db.student_api_keys.insert_one({
        "user_id": ObjectId(user_id),
        "provider": provider,
        "key_encrypted": key_encrypted,
        "model": model,
        "base_url": base_url,
        "is_active": True,
        "created_at": now_utc(),
    })


def list_student_api_keys(user_id):
    return list(get_db().student_api_keys.find({"user_id": ObjectId(user_id)}).sort("created_at", -1))


def get_student_active_key(user_id):
    return get_db().student_api_keys.find_one({"user_id": ObjectId(user_id), "is_active": True})


def deactivate_student_api_key(key_id, user_id):
    get_db().student_api_keys.update_one(
        {"_id": ObjectId(key_id), "user_id": ObjectId(user_id)}, {"$set": {"is_active": False}}
    )


# ---------------------------------------------------------------------------
# Project helpers
# ---------------------------------------------------------------------------
def create_project(user_id, title, author, topic=""):
    db = get_db()
    return db.projects.insert_one({
        "user_id": ObjectId(user_id),
        "title": title,
        "author": author,
        "topic": topic,
        "size": 12,
        "spacing": 1.5,
        "margin": 25,
        "outline": "\n".join([
            "Abstract", "Introduction", "Problem Statement",
            "Methodology", "Implementation", "Results", "Conclusion"
        ]),
        "formatting_analysis": {},
        "latex_source": "",
        "guide_email": "",
        "created_at": now_utc(),
        "updated_at": now_utc(),
    })


def list_projects_for_user(user_id):
    return list(get_db().projects.find({"user_id": ObjectId(user_id)}).sort("updated_at", -1))


def list_all_projects():
    return list(get_db().projects.find().sort("updated_at", -1))


def find_project_by_id(pid):
    return get_db().projects.find_one({"_id": ObjectId(pid)})


def find_projects_for_guide(guide_email):
    return list(get_db().projects.find({"guide_email": guide_email}).sort("updated_at", -1))


def update_project(pid, updates):
    updates["updated_at"] = now_utc()
    return get_db().projects.update_one({"_id": ObjectId(pid)}, {"$set": updates})


def delete_project(pid):
    db = get_db()
    db.sections.delete_many({"project_id": ObjectId(pid)})
    db.chat_messages.delete_many({"project_id": ObjectId(pid)})
    return db.projects.delete_one({"_id": ObjectId(pid)})


# ---------------------------------------------------------------------------
# Section helpers
# ---------------------------------------------------------------------------
def save_section(project_id, name, body):
    db = get_db()
    return db.sections.update_one(
        {"project_id": ObjectId(project_id), "name": name},
        {"$set": {"body": body, "updated_at": now_utc()}},
        upsert=True,
    )


def get_sections(project_id):
    return list(get_db().sections.find({"project_id": ObjectId(project_id)}).sort("order", ASCENDING))


def delete_sections(project_id):
    return get_db().sections.delete_many({"project_id": ObjectId(project_id)})


# ---------------------------------------------------------------------------
# Chat / memory helpers
# ---------------------------------------------------------------------------
def add_chat_message(project_id, role, content):
    db = get_db()
    return db.chat_messages.insert_one({
        "project_id": ObjectId(project_id),
        "role": role,
        "content": content,
        "timestamp": now_utc(),
    })


def get_chat_messages(project_id, limit=100):
    return list(get_db().chat_messages.find(
        {"project_id": ObjectId(project_id)}
    ).sort("timestamp", 1).limit(limit))


def clear_chat(project_id):
    return get_db().chat_messages.delete_many({"project_id": ObjectId(project_id)})


# ---------------------------------------------------------------------------
# Activity log helpers
# ---------------------------------------------------------------------------
def log_activity(user_id, user_email, action, target="", ip_address=""):
    db = get_db()
    return db.activity_logs.insert_one({
        "user_id": ObjectId(user_id) if user_id else None,
        "user_email": user_email,
        "action": action,
        "target": target,
        "timestamp": now_utc(),
        "ip_address": ip_address,
    })


def get_recent_activities(limit=100):
    return list(get_db().activity_logs.find().sort("timestamp", -1).limit(limit))


def get_user_activities(user_id, limit=100):
    return list(get_db().activity_logs.find(
        {"user_id": ObjectId(user_id)}
    ).sort("timestamp", -1).limit(limit))


# ---------------------------------------------------------------------------
# Formatting analysis
# ---------------------------------------------------------------------------
def save_formatting_analysis(project_id, analysis):
    return get_db().projects.update_one(
        {"_id": ObjectId(project_id)},
        {"$set": {"formatting_analysis": analysis, "updated_at": now_utc()}},
    )
