# ReportForge
Structure: app.py (routes), db.py (schema), ai.py (model calls), docs.py (uploads, exports), templates/, static/.

## Run (Windows)
    python -m venv venv
    venv\Scripts\activate
    pip install -r requirements.txt
    python test_app.py
    python app.py
Open http://127.0.0.1:5000. On macOS or Linux use `python3` and `source venv/bin/activate`.

## Docker
    docker build -t reportforge .
    docker run -p 8000:8000 -v rfdata:/data -e SECRET_KEY=change-to-a-long-random-value reportforge
For public hosting put HTTPS in front, and restrict the AI base URL and sign-ups first.

## More features
- Shared AI model: set the ADMIN_EMAIL environment variable, register that email first, then save a model.
- Guide review: enter the guide's email in a project; they register with it and see it under "To review".
- LaTeX preview: install Tectonic, MiKTeX or TeX Live. Use it only with trusted users; set LATEX=0 on a public server.

## Not included
Rich-text toolbar editor, browser extension, Marathi/Hindi in PDF, email verification, rate limits.
