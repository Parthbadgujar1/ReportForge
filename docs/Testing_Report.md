# Testing Report
## ReportForge — AI Report Generator

**Version:** 1.0  
**Date:** December 2026  
**Tested by:** Student Project Team

---

## 1. Testing Approach
Testing was done at three levels:
1. **Unit / Smoke testing** — automated test script (`test_app.py`)
2. **End-to-end testing** — manual browser-like flow (register → create → upload → draft → export)
3. **Access control testing** — verifying users cannot access others' projects

All tests were run against a fresh SQLite database so results are repeatable.

---

## 2. Automated Smoke Tests (`test_app.py`)

| Test | What it checks | Result |
|------|----------------|--------|
| Register new user | Account creation with 8+ char password | ✅ Passed |
| Create project | Project added and visible on dashboard | ✅ Passed |
| XSS protection | HTML tags in title are escaped, not executed | ✅ Passed |
| Chat note | Note saved and shown on project page | ✅ Passed |
| File upload | Text file uploaded and extracted | ✅ Passed |
| Save sections | Section text saved successfully | ✅ Passed |
| Export all formats | PDF, DOCX, PPTX, LaTeX all return 200 OK | ✅ Passed |
| Access control | Other user cannot open your project (404) | ✅ Passed |
| Format save | Outline saved and shown | ✅ Passed |
| LaTeX editor | LaTeX page loads | ✅ Passed |
| Add guide | Guide email saved | ✅ Passed |
| Guide review | Guide can view review page | ✅ Passed |
| Draft AI | Empty sections drafted with AI | ✅ Passed |
| Completeness check | Under-40-word sections flagged | ✅ Passed |
| Forget note | Note deleted from memory | ✅ Passed |
| Delete project | Project removed permanently | ✅ Passed |
| Logout | Session cleared | ✅ Passed |
| Rate limiting | 5 failed logins block further attempts | ✅ Passed |

**Result: All 17 automated tests passed.**

---

## 3. Manual End-to-End Test

The following full user flow was verified manually:

1. Register as a new user
2. Sign in and see the dashboard
3. Create a new report project
4. Add a chat note ("I built the dashboard using React")
5. Upload **3 files at once** (alpha.txt, beta.txt, gamma.txt)
6. Confirm all 3 files appear as notes on the project page
7. Write content in all 7 report sections
8. Save all sections → "All sections are filled" message shown
9. Export as PDF ✅, Word ✅, PowerPoint ✅, LaTeX ✅
10. Open the LaTeX editor and preview
11. Register a second user as guide
12. Add guide email to the project
13. Sign in as guide → access the review page ✅
14. Guide tries to open the editor → correctly denied (404) ✅
15. Guide leaves a comment → "Comment sent" ✅
16. Sign out ✅

**Result: End-to-end flow passed completely.**

---

## 4. Multi-File Upload Test

Uploading multiple files in a single request was tested:

| Files uploaded | Result |
|----------------|--------|
| 3 text files (alpha, beta, gamma) | ✅ All 3 extracted and saved as notes |

The file input uses the `multiple` attribute, so users can select many files at once from their computer.

---

## 5. Access Control Tests

| Scenario | Expected | Result |
|----------|----------|--------|
| User A opens User B's project | 404 Not Found | ✅ Correct |
| Non-guide opens review page | 404 Not Found | ✅ Correct |
| Unsigned user opens project | Redirected to home | ✅ Correct |

---

## 6. Known Limitations (Documented)

| Limitation | Notes |
|------------|-------|
| AI features need a valid API key | Without a key, users can still write sections by hand |
| LaTeX preview needs Tectonic / MiKTeX / TeX Live | If missing, export still works; only local preview fails |
| Marathi/Hindi text may not render in PDF | Use Word (DOCX) download for non-English scripts |
| API keys stored in memory only | Keys are cleared when the server restarts |

---

## 7. Conclusion
All core features (auth, projects, notes, file upload, section drafting, export, guide review, access control) have been tested and are working correctly. The application is ready for faculty demonstration.
