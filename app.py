"""ReportForge application factory and main entry point."""
import os, secrets
from flask import Flask, render_template, abort, session, redirect, url_for, cli
from src import models
from src.auth import is_authenticated, current_user, hash_password
from src.utils.rbac import login_required

# Blueprints
from src.routes.auth import bp as auth_bp
from src.routes.admin import bp as admin_bp
from src.routes.student import bp as student_bp
from src.routes.projects import bp as projects_bp


def create_app():
    app = Flask(__name__, template_folder="templates", static_folder="static")
    app.config.from_object("config.Config")

    # Ensure uploads folder
    os.makedirs("static/uploads", exist_ok=True)

    # Initialize MongoDB indexes on first request
    @app.before_request
    def _init_db():
        try:
            models.get_db()
        except Exception:
            pass  # DB will fail gracefully on routes that need it

    # Inject user into all templates
    @app.context_processor
    def inject_user():
        return dict(
            is_authenticated=is_authenticated(),
            current_user=current_user(),
            role=session.get("role"),
        )

    # Error handlers
    @app.errorhandler(403)
    def forbidden(e):
        return render_template("errors/403.html"), 403

    @app.errorhandler(404)
    def not_found(e):
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def server_error(e):
        return render_template("errors/500.html"), 500

    # Register blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(student_bp)
    app.register_blueprint(projects_bp)

    # --- Admin auto-seed on first run ---
    # Set ADMIN_EMAIL and ADMIN_PASSWORD in .env to create the admin account automatically.
    with app.app_context():
        admin_email = os.getenv("ADMIN_EMAIL")
        admin_password = os.getenv("ADMIN_PASSWORD")
        if admin_email:
            admin_email = admin_email.strip().lower()
            existing = models.find_user_by_email(admin_email)
            if not existing:
                if not admin_password:
                    admin_password = secrets.token_urlsafe(16)
                    print(f"\n*** GENERATED ADMIN PASSWORD for {admin_email}: {admin_password} ***\n")
                pw_hash = hash_password(admin_password)
                models.create_user(admin_email, pw_hash, "admin")
                print(f"*** Admin account created: {admin_email} ***\n")
            else:
                # Ensure existing account is admin
                models.get_db().users.update_one(
                    {"email": admin_email}, {"$set": {"role": "admin"}}
                )

    # CLI command: flask seed-admin
    @app.cli.command("seed-admin")
    def seed_admin():
        """Create or promote the admin account from ADMIN_EMAIL / ADMIN_PASSWORD env vars."""
        with app.app_context():
            email = os.getenv("ADMIN_EMAIL")
            password = os.getenv("ADMIN_PASSWORD")
            if not email:
                print("ERROR: Set ADMIN_EMAIL in .env first.")
                return
            email = email.strip().lower()
            if not password:
                password = secrets.token_urlsafe(16)
                print(f"Generated password: {password}")
            existing = models.find_user_by_email(email)
            if existing:
                models.get_db().users.update_one(
                    {"email": email}, {"$set": {"role": "admin", "password_hash": hash_password(password)}}
                )
                print(f"Promoted {email} to admin.")
            else:
                models.create_user(email, hash_password(password), "admin")
                print(f"Created admin: {email}")

    # Root route
    @app.route("/")
    def index():
        if not is_authenticated():
            return redirect(url_for("auth.login"))
        role = session.get("role")
        if role == "admin":
            return redirect(url_for("admin.dashboard"))
        return redirect(url_for("student.dashboard"))

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
