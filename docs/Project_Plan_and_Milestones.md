# Project Plan with Milestones
## ReportForge — AI Report Generator

**Version:** 1.0  
**Date:** December 2026  
**Duration:** One semester (~14 weeks)

---

## 1. Overview
This plan outlines the Software Development Life Cycle (SDLC) phases for building ReportForge. Each phase has a milestone with a demo for the faculty guide.

---

## 2. SDLC Phases & Milestones

| Week | Phase | Milestone | Deliverable | Demo |
|------|-------|-----------|-------------|------|
| 1–2 | Problem Identification & Literature Survey | M1: Problem statement approved | Problem identification report, literature survey | Idea presentation |
| 3–4 | Requirement Specification & Feasibility | M2: SRS completed | SRS.md, feature list, tech stack | Requirements review |
| 5–6 | System Architecture & Database Design | M3: Design document ready | System_Design_Document.md, ER diagram, schema | Design review |
| 7–8 | UI/UX Design | M4: UI mockups finalized | Wireframes, CSS theme, navigation flow | UI review |
| 9–10 | Frontend & Backend Development | M5: Core features working | Login, projects, chat, sections, export | Feature demo |
| 11 | Database Integration & API | M6: Database connected, AI integrated | Working DB, AI draft/chat, file upload | Integration demo |
| 12 | User Authentication & Authorization | M7: Auth tested | Login/register, access control, CSRF | Security demo |
| 13 | Testing, Debugging & Optimization | M8: All tests pass | Testing_Report.md, bug fixes | Testing demo |
| 14 | Deployment, Documentation & Final Demo | M9: Deployed + report ready | Deployment guide, final report, presentation | Final demonstration |

---

## 3. Key Deliverables

| Document | File | Purpose |
|----------|------|---------|
| Software Requirement Specification | `SRS.md` | What the system must do |
| System Design Document | `System_Design_Document.md` | How the system is built |
| Project Plan | `Project_Plan_and_Milestones.md` | Schedule and milestones |
| Source Code | Git repository | Application code |
| Test Cases & Report | `Testing_Report.md` | What was tested and results |
| Deployment Guide | `Deployment_Guide.md` | How to host the app |
| Final Project Report | `Final_Project_Report.md` | Full semester summary |

---

## 4. Risk Management

| Risk | Impact | Mitigation |
|------|--------|------------|
| AI API key invalid or quota exceeded | High | Test with a valid key; show clear error message |
| LaTeX engine not installed | Medium | Warn user; offer Word/PDF export instead |
| File upload too large | Low | 25 MB limit enforced by Flask |
| User forgets password | Low | Email-based reset not included; user re-registers |

---

## 5. Tools & Version Control

- **Version Control:** Git (local repository, with commits at each milestone)
- **Hosting:** Can be deployed on any Python-supported platform (e.g., Render, Railway, PythonAnywhere, or a college server)
- **Database:** SQLite (single file, easy to back up)
