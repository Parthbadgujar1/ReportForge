"""Smoke test: register, create, chat, upload, save, export, access control."""
import io, os, tempfile
os.environ["DB_PATH"] = tempfile.mktemp()
from app import app
c = app.test_client()
def post(url, **data):
    c.get("/")
    with c.session_transaction() as s: data["csrf"] = s["csrf"]
    return c.post(url, data=data, follow_redirects=True)
post("/", do="register", email="a@b.com", password="password1")
assert b"My <b>" not in post("/", do="project", title="My <b> & 50%_", author="Me").data
assert b"built a site" in post("/p/1", do="chat", text="I built a site").data
assert b"hello file" in post("/p/1", do="upload", file=(io.BytesIO(b"hello file"), "n.txt")).data
post("/p/1", do="save", Abstract="Cost & <tag> 100%")
for k in ("pdf", "docx", "pptx", "tex"): assert c.get(f"/p/1/export/{k}").status_code == 200
assert c.post("/", data={"do": "logout"}).status_code == 400  # missing CSRF token
post("/", do="logout"); post("/", do="register", email="x@y.com", password="password1")
assert c.get("/p/1").status_code == 404

post("/", do="logout"); post("/", do="login", email="a@b.com", password="password1")
assert b"Scope" in post("/p/1", do="format", size="12", spacing="1.5", margin="25", outline="Scope\nResults").data
assert c.get("/p/1/latex").status_code == 200
post("/p/1", do="guide", email="x@y.com")
post("/", do="logout"); post("/", do="login", email="x@y.com", password="password1")
assert c.get("/p/1/review").status_code == 200 and c.get("/p/1").status_code == 404

post("/", do="logout"); post("/", do="login", email="a@b.com", password="password1")
assert b"typed before draft" in post("/p/1", do="draft", Scope="typed before draft").data
assert b"under 40 words" in c.get("/p/1").data
assert c.get("/p/1/export/pdf").status_code == 200
assert b"built a site" not in post("/p/1", do="forget", id="1").data
post("/p/1", do="delete"); assert c.get("/p/1").status_code == 404
post("/", do="logout")
for _ in range(5): post("/", do="login", email="a@b.com", password="wrong-pass")
assert b"Too many attempts" in post("/", do="login", email="a@b.com", password="password1").data
print("All tests passed")
