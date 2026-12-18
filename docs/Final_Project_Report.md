# Final Project Report
## ReportForge — AI Report Generator

**Course:** Major Web Application Project  
**Version:** 1.0  
**Date:** December 2026  
**Team:** Student Project Team  
**Guide:** Faculty Guide

---

## 1. Abstract

ReportForge is a full-stack web application that helps students create, format, and export academic and technical reports. Built with Python and Flask, the application allows users to register, create projects, take AI-assisted notes, upload multiple files at once, draft report sections, customize formatting, and export the final report as PDF, Word (DOCX), PowerPoint (PPTX), or LaTeX. A faculty guide can review assigned projects and leave comments. The project follows the complete Software Development Life Cycle (SDLC) and uses a modern, simple, and attractive user interface.

---

## 2. Problem Statement

Students often struggle to organize their project notes, format reports according to college guidelines, and produce professional-looking documents in multiple formats. Existing tools either require paid subscriptions, lack AI assistance, or do not support guide review workflows. ReportForge addresses these problems by providing a free, open-source, student-focused report generator with AI integration and multi-format export.

---

## 3. Objectives

1. Build a user authentication system (register, login, logout, password hashing)
2. Allow users to create and manage report projects
3. Enable AI-powered note taking and section drafting
4. Support uploading multiple files at once (PDF, DOCX, TXT, code, ZIP, audio)
5. Allow format customization (font size, spacing, margin, sections)
6. Export reports to PDF, DOCX, PPTX, and LaTeX
7. Enable faculty guide review and commenting
8. Ensure role-based access control (users access only their own projects)
9. Provide a clean, simple, modern, mobile-friendly UI
10. Follow the complete SDLC with documentation

---

## 4. System Design Summary

### Architecture
- **Frontend:** HTML5, CSS3, Jinja2 templates (server-rendered)
- **Backend:** Python, Flask
- **Database:** SQLite (`reportforge.db`)
- **AI:** OpenAI-compatible chat API (user-provided key)
- **Export:** ReportLab, python-docx, python-pptx

### Key Tables
- `users` — registered users
- `projects` — report projects with format settings
- `memory` — chat notes, uploaded file text, guide comments
- `sections` — report section content

### Routes
- `/` — Home / dashboard / auth / AI settings
- `/p/<id>` — Project workspace
- `/p/<id>/export/<kind>` — Export (pdf, docx, pptx, tex)
- `/p/<id>/latex` — LaTeX editor
- `/p/<id>/review` — Guide review

---

## 5. Features Implemented

| Feature | Description |
|---------|-------------|
| User Authentication | Register, login, logout with hashed passwords and CSRF protection |
| Project Management | Create, view, edit, delete projects |
| AI Chat Notes | Add notes remembered as project context |
| Multi-File Upload | Upload many files at once (PDF, DOCX, TXT, code, ZIP, audio) |
| Section Drafting | Write or AI-draft report sections |
| Format Settings | Font size, line spacing, margin, section outline |
| Multi-Format Export | PDF, Word, PowerPoint, LaTeX |
| Guide Review | Assign a guide; guide reviews and comments |
| LaTeX Editor | Edit raw LaTeX source with preview |
| Access Control | Users only access their own projects |

---

## 6. UI/UX Design

The interface was redesigned to be **simple, clean, unique, and attractive**:

- **Glassmorphism cards** with subtle blur and borders
- **Gradient background** with soft blue/indigo tones
- **Responsive layout** — works on mobile and desktop
- **Sticky project chat** column for easy note-taking while writing
- **Color-coded flash messages** (success, error, info, warning)
- **Clear buttons** with hover effects and smooth transitions
- **Unsaved changes warning** before leaving the page

---

## 7. Testing Summary

All features were tested using:
- Automated smoke tests (`test_app.py`) — **all 17 tests passed**
- End-to-end manual testing — full user flow verified
- Multi-file upload test — 3 files uploaded simultaneously
- Access control testing — cross-user access correctly blocked

See `Testing_Report.md` for full details.

---

## 8. Deployment

The app can be deployed locally or on cloud platforms (Render, Railway, PythonAnywhere, or Docker). See `Deployment_Guide.md` for step-by-step instructions.

---

## 9. Documents Submitted

| Document | File |
|----------|------|
| Software Requirement Specification | `SRS.md` |
| System Design Document | `System_Design_Document.md` |
| Project Plan with Milestones | `Project_Plan_and_Milestones.md` |
| Testing Report | `Testing_Report.md` |
| Deployment Guide | `Deployment_Guide.md` |
| Final Project Report | `Final_Project_Report.md` |

---

## 10. Limitations & Future Work

### Limitations
- AI features require a valid API key provided by the user
- LaTeX preview requires Tectonic, MiKTeX, or TeX Live installed locally
- Marathi/Hindi text may not render in PDF (use Word download instead)
- API keys are stored in memory only (cleared on server restart)

### Future Enhancements
- Rich-text editor for sections
- Google OAuth login
- Email notifications for guide comments
- Real-time collaboration
- Mobile app version
- Cloud storage for uploaded files

---

## 11. Conclusion

ReportForge successfully delivers a complete, working report generation web application. It follows the full SDLC, uses modern web technologies, provides an attractive and simple user interface, supports multi-file upload, and includes all required project documentation. The application is ready for faculty demonstration and academic submission.
