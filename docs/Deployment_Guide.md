# Deployment Guide
## ReportForge — AI Report Generator

**Version:** 1.0  
**Date:** December 2026

---

## 1. Prerequisites

Install these on the server/computer where you will host the app:

| Tool | Purpose |
|------|---------|
| Python 3.8+ | Run the Flask application |
| pip | Install Python packages |
| Git | Clone or upload the source code |
| (Optional) Tectonic / MiKTeX / TeX Live | Needed only for LaTeX preview |

---

## 2. Local Deployment (Development)

### Step 1: Get the code
```bash
# If using Git
git clone <your-repo-url>
cd reportforge

# Or copy the project folder directly
```

### Step 2: Create a virtual environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Mac / Linux
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Run the tests
```bash
python test_app.py
```
You should see: `All tests passed`

### Step 5: Start the app
```bash
python app.py
```
Open your browser and go to: **http://127.0.0.1:5000**

---

## 3. Environment Variables

Create a `.env` file or set these variables before running:

| Variable | Example | Purpose |
|----------|---------|---------|
| `SECRET_KEY` | `a-long-random-secret-string` | Session security (change this!) |
| `DB_PATH` | `reportforge.db` | Location of the SQLite database file |
| `ADMIN_EMAIL` | `admin@college.edu` | Email of the admin (shared AI model) |
| `LATEX` | `0` | Set to `0` to disable LaTeX preview on public servers |

### Windows (PowerShell)
```powershell
$env:SECRET_KEY = "change-this-to-a-long-random-value"
$env:ADMIN_EMAIL = "admin@college.edu"
python app.py
```

### Mac / Linux (bash)
```bash
export SECRET_KEY="change-this-to-a-long-random-value"
export ADMIN_EMAIL="admin@college.edu"
python app.py
```

---

## 4. Cloud Deployment Options

You can deploy ReportForge on any platform that supports Python. Three common options:

### Option A: Render (render.com) — Recommended (free tier available)
1. Push your code to a GitHub repository
2. Connect Render to your GitHub repo
3. Create a **Web Service**
4. Set build command: `pip install -r requirements.txt`
5. Set start command: `gunicorn app:app` or `python app.py`
6. Add environment variables: `SECRET_KEY`, `ADMIN_EMAIL`
7. Deploy!

### Option B: PythonAnywhere (pythonanywhere.com)
1. Create an account and start a free beginner web app
2. Upload your project files via the file manager
3. Set up a virtual environment and install `requirements.txt`
4. Configure the WSGI file to point to `app.py`
5. Set environment variables in the dashboard

### Option C: Railway (railway.app)
1. Connect your GitHub repository
2. Railway detects Python and deploys automatically
3. Add environment variables in the Railway dashboard

---

## 5. Docker Deployment (Optional)

A `Dockerfile` is included in the project.

```bash
# Build the image
docker build -t reportforge .

# Run the container
docker run -p 8000:5000 \
  -e SECRET_KEY="your-secret-key" \
  -e ADMIN_EMAIL="admin@college.edu" \
  reportforge
```

Access the app at **http://localhost:8000**

---

## 6. Security Checklist for Public Hosting

Before making the app public, do the following:

- [ ] Change `SECRET_KEY` to a long random value
- [ ] Set `ADMIN_EMAIL` only if you want a shared AI model
- [ ] Put HTTPS in front (use a reverse proxy like Nginx or Cloudflare)
- [ ] Restrict sign-ups if needed (only allow known email addresses)
- [ ] Do not share your AI API key with students; let each student enter their own
- [ ] Consider setting `LATEX=0` to disable raw LaTeX execution on public servers

---

## 7. Troubleshooting

| Problem | Solution |
|---------|----------|
| `ModuleNotFoundError` | Run `pip install -r requirements.txt` |
| App won't start | Check that `SECRET_KEY` is set and port 5000 is free |
| LaTeX preview fails | Install Tectonic, MiKTeX, or TeX Live, or set `LATEX=0` |
| PDF export fails | Make sure ReportLab is installed (`pip install reportlab`) |
| Cannot log in | Make sure you registered first; check email spelling |

---

## 8. Backing Up Data

The entire database is stored in a single file: `reportforge.db`.  
To back up, simply copy this file:
```bash
cp reportforge.db reportforge_backup.db
```
