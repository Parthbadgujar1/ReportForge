# System Design Document
## ReportForge — AI Report Generator

**Version:** 1.0  
**Date:** December 2026

---

## 1. System Architecture

ReportForge is a **server-rendered Flask web application**. The browser sends HTML form requests to the Flask server, which processes them and returns rendered HTML pages. There is no separate frontend framework — the UI is built with Jinja2 templates and modern CSS.

```
┌─────────────┐      HTTP/HTML      ┌──────────────────┐
│   Browser   │ ◄─────────────────► │  Flask Server    │
│  (Client)   │                     │  (app.py)        │
└─────────────┘                     └────────┬─────────┘
                                             │
                             ┌───────────────┴───────────────┐
                             ▼                               ▼
                      ┌──────────┐                    ┌────────────┐
                      │  SQLite  │                    │  AI API    │
                      │  Database│                    │  (OpenAI-   │
                      │ reportforge.db │              │   compatible)│
                      └──────────┘                    └────────────┘
```

### Components
| Component | Responsibility |
|-----------|--------------|
| `app.py` | Routes, authentication, CSRF protection, request handling |
| `db.py` | SQLite connection, schema creation, query helper |
| `ai.py` | Calls the AI chat API and audio transcription API |
| `docs.py` | Reads uploaded files; generates PDF, DOCX, PPTX, LaTeX |
| `templates/` | Jinja2 HTML pages |
| `static/style.css` | Modern CSS styling |

---

## 2. Database Design (ER / Schema)

All data is stored in a single SQLite file: `reportforge.db`.

### Tables

**users**
| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER PK | Unique user ID |
| email | TEXT UNIQUE | User email (login ID) |
| pw | TEXT | Hashed password |

**projects**
| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER PK | Unique project ID |
| user_id | INTEGER | Owner user ID (FK to users) |
| title | TEXT | Report title |
| author | TEXT | Author name(s) |
| size | INTEGER | Font size (default 12) |
| spacing | REAL | Line spacing (default 1.5) |
| margin | INTEGER | Margin in mm (default 25) |
| outline | TEXT | Section outline, one per line |
| latex | TEXT | Custom LaTeX source (optional) |
| guide | TEXT | Guide email (optional) |

**memory**
| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER PK | Unique note ID |
| project_id | INTEGER | Project ID (FK to projects) |
| role | TEXT | Note role: you / ai / file / guide |
| text | TEXT | Note content |

**sections**
| Column | Type | Description |
|--------|------|-------------|
| project_id | INTEGER | Project ID (part of PK) |
| name | TEXT | Section name (part of PK) |
| body | TEXT | Section content |

### Relationships
- One user → many projects (1:N)
- One project → many memory notes (1:N)
- One project → many sections (1:N)
- One project → one guide email (1:1)

---

## 3. Route Design

| Route | Method | Purpose |
|-------|--------|---------|
| `/` | GET/POST | Home: login, register, create project, AI settings, logout |
| `/p/<pid>` | GET/POST | Project workspace: chat, upload, format, sections, export, delete |
| `/p/<pid>/export/<kind>` | GET | Export as pdf, docx, pptx, or tex |
| `/p/<pid>/latex` | GET/POST | Raw LaTeX editor and preview |
| `/p/<pid>/review` | GET/POST | Guide review page with commenting |

---

## 4. AI Integration Flow

1. User saves OpenAI-compatible API settings (base URL, model, key, speech model) on home page.
2. Settings are stored in memory (`KEYS` dictionary), never written to disk.
3. When drafting or chatting, the app sends project facts + user input to the AI API.
4. The AI responds with section text or a brief reply.
5. For file uploads, extracted text is saved as a "file" note for context.

---

## 5. Export Generation

| Format | Library | Output |
|--------|---------|--------|
| PDF | ReportLab | A4 document with TOC, styled headings, page numbers |
| DOCX | python-docx | Word document with headings and formatted paragraphs |
| PPTX | python-pptx | Slide deck: title slide + one slide per section |
| LaTeX (.tex) | Custom template | Compilable LaTeX source file |
