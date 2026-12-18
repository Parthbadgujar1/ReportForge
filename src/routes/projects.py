"""Project routes: workspace, chat, upload, sections, formatting, export, latex."""
import io
from flask import Blueprint, request, render_template, redirect, url_for, flash, abort, send_file
from src import models
from src.auth import is_authenticated, current_user, logout_user
from src.utils.rbac import login_required, student_required, admin_or_guide_required
from src.services import ai_service, file_service, formatting_service, export_service

bp = Blueprint("projects", __name__, url_prefix="/p")


def _owns_project(project, uid):
    return str(project["user_id"]) == uid


def _can_access(project, user):
    if not project:
        return False
    role = user["role"]
    uid = str(user["_id"])
    if role == "admin":
        return True
    if role == "student":
        return _owns_project(project, uid)
    if role == "guide":
        return project.get("guide_email") == user.get("email")
    return False


@bp.route("/<int:pid>")
@login_required
def workspace(pid):
    project = models.find_project_by_id(pid)
    if not project or not _can_access(project, current_user()):
        abort(404)
    user = current_user()
    sections = models.get_sections(pid)
    secs = [(s["name"], s["body"]) for s in sections]
    mem = models.get_chat_messages(pid)
    personal_key = models.get_student_active_key(str(user["_id"])) if user["role"] == "student" else None
    is_owner = _owns_project(project, str(user["_id"]))
    return render_template(
        "projects/workspace.html",
        user=user, project=project, secs=secs, mem=mem, personal_key=personal_key, is_owner=is_owner,
    )


@bp.route("/<int:pid>", methods=["POST"])
@login_required
def workspace_post(pid):
    project = models.find_project_by_id(pid)
    if not project or not _can_access(project, current_user()):
        abort(404)
    user = current_user()
    f = request.form
    do = f.get("do")

    try:
        if do == "chat":
            text = f.get("text", "").strip()
            if text:
                models.add_chat_message(pid, "user", text)
                # Build facts from project + sections
                facts = f"Title: {project.get('title','')}\nAuthor: {project.get('author','')}\nTopic: {project.get('topic','')}"
                sections = models.get_sections(pid)
                for s in sections:
                    facts += f"\nSection [{s['name']}]: {s['body'][:500]}"
                ai_text, source = ai_service.ask_with_fallback(
                    "Reply to the student's note and ask one helpful follow-up question about their report.",
                    facts,
                )
                models.add_chat_message(pid, "ai", ai_text)
                flash(f"AI responded ({source}).", "success")

        elif do == "upload":
            files = request.files.getlist("file")
            if not files or all(not fn.filename for fn in files):
                flash("Please select at least one file.", "error")
                return redirect(url_for("projects.workspace", pid=pid))
            extracted_parts = []
            for up in files:
                if not up.filename:
                    continue
                data = up.read()
                text = file_service.read_single(up.filename, data)
                models.add_chat_message(pid, "file", f"[{up.filename}]\n{text[:50000]}")
                extracted_parts.append(up.filename)
            flash(f"Uploaded {len(extracted_parts)} file(s): {', '.join(extracted_parts)}.", "success")

        elif do == "save_section":
            name = f.get("name", "").strip()
            body = f.get("body", "")
            if name:
                models.save_section(pid, name, body)
                flash(f"Section '{name}' saved.", "success")

        elif do == "save_sections":
            # Expects multiple section fields named section_<name>
            for key, value in f.items():
                if key.startswith("section_"):
                    name = key[len("section_"):]
                    models.save_section(pid, name, value)
            flash("All sections saved.", "success")

        elif do == "format":
            project_id = str(pid)
            models.update_project(pid, {
                "size": int(f.get("size", 12)),
                "spacing": float(f.get("spacing", 1.5)),
                "margin": int(f.get("margin", 25)),
                "outline": f.get("outline", ""),
            })
            flash("Format saved.", "success")

        elif do == "analyze_format":
            up = request.files.get("file")
            if not up or not up.filename:
                flash("Please upload an official formatting PDF/DOCX.", "error")
            else:
                data = up.read()
                analysis = formatting_service.analyze_formatting_pdf(up.filename, data)
                formatting_service.apply_formatting_to_project(str(pid), analysis)
                flash("Formatting analyzed and applied from official document.", "success")

        elif do == "add_guide":
            email = f.get("guide_email", "").strip().lower()
            models.update_project(pid, {"guide_email": email})
            flash("Guide email saved.", "success")

        elif do == "delete":
            models.delete_project(pid)
            flash("Project deleted permanently.", "warning")
            return redirect(url_for("student.dashboard"))

    except Exception as ex:
        flash(f"Action failed: {ex}", "error")

    return redirect(url_for("projects.workspace", pid=pid))


@bp.route("/<int:pid>/sections")
@login_required
def sections(pid):
    project = models.find_project_by_id(pid)
    if not project or not _can_access(project, current_user()):
        abort(404)
    sections = models.get_sections(pid)
    return render_template("projects/sections.html", user=current_user(), project=project, sections=sections)


@bp.route("/<int:pid>/export/<kind>")
@login_required
def export(pid, kind):
    project = models.find_project_by_id(pid)
    if not project or not _can_access(project, current_user()):
        abort(404)
    if kind not in ("pdf", "docx", "pptx", "tex"):
        abort(404)

    sections = models.get_sections(pid)
    secs = [(s["name"], s["body"] or f"[TO BE ADDED: {s['name']}]") for s in sections]
    formatting = project.get("formatting_analysis", {})

    try:
        if kind == "pdf":
            data = export_service.generate_pdf(project, secs, formatting)
            mimetype = "application/pdf"
            fname = "report.pdf"
        elif kind == "docx":
            data = export_service.generate_docx(project, secs, formatting)
            mimetype = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
            fname = "report.docx"
        elif kind == "pptx":
            data = export_service.generate_pptx(project, secs)
            mimetype = "application/vnd.openxmlformats-officedocument.presentationml.presentation"
            fname = "report.pptx"
        elif kind == "tex":
            data = export_service.generate_latex(project, secs, formatting)
            mimetype = "application/x-latex"
            fname = "report.tex"
        else:
            abort(404)

        return send_file(
            io.BytesIO(data),
            mimetype=mimetype,
            as_attachment=True,
            download_name=fname,
        )
    except Exception as ex:
        flash(f"Export failed: {ex}", "error")
        return redirect(url_for("projects.workspace", pid=pid))


@bp.route("/<int:pid>/latex", methods=["GET", "POST"])
@login_required
def latex_editor(pid):
    project = models.find_project_by_id(pid)
    if not project or not _can_access(project, current_user()):
        abort(404)
    if request.method == "POST":
        source = request.form.get("source", "")
        action = request.form.get("do", "save")
        models.update_project(pid, {"latex_source": source})
        if action == "save":
            flash("LaTeX source saved.", "success")
        return redirect(url_for("projects.latex_editor", pid=pid))
    return render_template(
        "projects/latex_editor.html",
        user=current_user(), project=project,
        source=project.get("latex_source", ""),
    )


@bp.route("/create", methods=["POST"])
@login_required
@student_required
def create_project():
    user = current_user()
    title = request.form.get("title", "").strip()
    author = request.form.get("author", "").strip()
    topic = request.form.get("topic", "").strip()
    if not title or not author:
        flash("Title and author are required.", "error")
        return redirect(url_for("student.dashboard"))
    pid = models.create_project(str(user["_id"]), title, author, topic)
    models.log_activity(str(user["_id"]), user["email"], "create_project", str(pid.inserted_id))
    flash("Report created successfully.", "success")
    return redirect(url_for("projects.workspace", pid=pid.inserted_id))


@bp.route("/<int:pid>/save-sections", methods=["POST"])
@login_required
def save_sections(pid):
    project = models.find_project_by_id(pid)
    if not project or not _can_access(project, current_user()):
        abort(404)
    for key, value in request.form.items():
        if key.startswith("section_"):
            name = key[len("section_"):]
            models.save_section(pid, name, value)
    flash("All sections saved.", "success")
    return redirect(url_for("projects.workspace", pid=pid))


@bp.route("/<int:pid>/draft", methods=["POST"])
@login_required
def draft_sections(pid):
    project = models.find_project_by_id(pid)
    if not project or not _can_access(project, current_user()):
        abort(404)
    # Build facts from existing content
    facts = f"Title: {project.get('title','')}\nAuthor: {project.get('author','')}\nTopic: {project.get('topic','')}"
    sections = models.get_sections(pid)
    outline = project.get("outline", "").split("\n")
    drafted = 0
    try:
        for name in outline:
            name = name.strip()
            if not name:
                continue
            existing = next((s for s in sections if s["name"] == name), None)
            if existing and existing["body"].strip():
                continue
            ai_text, source = ai_service.ask_with_fallback(
                f"Write the '{name}' section of a technical/academic report. Use professional tone and include placeholders [TO BE ADDED: ...] for missing data.",
                facts,
            )
            models.save_section(pid, name, ai_text)
            drafted += 1
        flash(f"Drafted {drafted} empty section(s) with AI ({source}).", "success")
    except Exception as ex:
        flash(f"Drafting failed: {ex}", "error")
    return redirect(url_for("projects.workspace", pid=pid))


@bp.route("/help")
@login_required
def help_page():
    return render_template("projects/help.html", user=current_user())
