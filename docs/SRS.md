# Software Requirement Specification (SRS)
## ReportForge — AI Report Generator

**Version:** 1.0  
**Date:** December 2026  
**Prepared by:** Student Project Team  
**Course:** Major Web Application Project

---

## 1. Introduction

### 1.1 Purpose
ReportForge is a web application that helps students and professionals create formatted academic and technical reports. Users can write notes, upload files, draft sections with AI assistance, and export the final report as PDF, Word (DOCX), PowerPoint (PPTX), or LaTeX.

### 1.2 Scope
The application provides:
- User registration and login
- Project creation and management
- AI-powered note taking and section drafting
- File upload (PDF, DOCX, TXT, code, ZIP, audio) — multiple files at once
- Format customization (font size, spacing, margin, sections)
- Guide review and commenting
- Export to PDF, DOCX, PPTX, and LaTeX
- Raw LaTeX editor with preview

### 1.3 Users
| User Type | Role |
|-----------|------|
| Student / Author | Creates projects, writes sections, exports reports |
| Faculty Guide | Reviews assigned projects and leaves comments |
| Admin | Shares a common AI model with all users |

---

## 2. Functional Requirements

| ID | Requirement | Description |
|----|-------------|-------------|
| FR1 | User Registration | New users can register with email and password (8+ characters) |
| FR2 | User Login | Registered users can sign in securely |
| FR3 | Project Creation | Users can create a report project with title and author |
| FR4 | Project Dashboard | Users see a list of their own projects |
| FR5 | AI Notes | Users can add text notes remembered as project context |
| FR6 | File Upload | Users can upload multiple files at once (PDF, DOCX, TXT, code, ZIP, audio) |
| FR7 | Section Drafting | Users can write or AI-draft report sections |
| FR8 | Format Settings | Users can set font size, line spacing, margin, and section outline |
| FR9 | Export | Reports can be exported as PDF, DOCX, PPTX, and LaTeX |
| FR10 | Guide Review | Users can assign a guide email; guides can review and comment |
| FR11 | LaTeX Editor | Users can edit raw LaTeX source and preview output |
| FR12 | Delete Project | Users can permanently delete their own projects |
| FR13 | Access Control | Users can only access their own projects; guides only access assigned projects |

---

## 3. Non-Functional Requirements

| Category | Requirement |
|----------|-------------|
| Usability | Clean, simple, mobile-friendly interface; clear buttons and messages |
| Security | Passwords hashed; CSRF protection on all forms; session-based auth |
| Performance | Pages load quickly; file text limited to 50,000 characters per upload |
| Reliability | CSRF token validation; graceful error messages for failed AI/export |
| Compatibility | Works on Chrome, Firefox, Edge; responsive on mobile and desktop |

---

## 4. Technology Stack

| Layer | Technology |
|-------|------------|
| Frontend | HTML5, CSS3 (modern glassmorphism design), Jinja2 templates |
| Backend | Python, Flask |
| Database | SQLite |
| AI Integration | OpenAI-compatible chat API (user-provided key) |
| File Export | ReportLab (PDF), python-docx (Word), python-pptx (PowerPoint) |
| File Parsing | pypdf (PDF), python-docx (DOCX), zipfile (ZIP) |

---

## 5. Constraints
- AI model settings are stored in memory only (cleared on server restart)
- LaTeX preview requires Tectonic, MiKTeX, or TeX Live installed locally
- Marathi/Hindi text may not render in PDF; use Word download for those languages
- Maximum upload size: 25 MB per file
