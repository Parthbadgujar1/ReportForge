"""Reads uploads and writes PDF, DOCX and LaTeX."""
import io, zipfile
from reportlab.platypus.tableofcontents import TableOfContents
from xml.sax.saxutils import escape
from pypdf import PdfReader
from docx import Document
from docx.shared import Pt, Mm
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, PageBreak, Spacer
TEXT = (".txt", ".md", ".py", ".js", ".java", ".html", ".css", ".c", ".cpp", ".json", ".csv")

def read(name, data, inside_zip=False):
    n = name.lower()
    if n.endswith(TEXT): return data.decode("utf-8", "ignore")
    if n.endswith(".pdf"): return "\n".join(p.extract_text() or "" for p in PdfReader(io.BytesIO(data)).pages)
    if n.endswith(".docx"): return "\n".join(p.text for p in Document(io.BytesIO(data)).paragraphs)
    if n.endswith(".zip") and not inside_zip:   # read in memory, never extract or run
        z = zipfile.ZipFile(io.BytesIO(data))
        files = [i for i in z.infolist() if i.filename.lower().endswith(TEXT) and i.file_size < 200_000][:40]
        return "\n".join(f"--- {i.filename}\n{read(i.filename, z.read(i), True)}" for i in files)
    raise ValueError("Use PDF, DOCX, ZIP, or a text or code file.")

class Report(SimpleDocTemplate):
    def afterFlowable(self, f):  # record headings for the contents page
        if isinstance(f, Paragraph) and f.style.name == "Heading1":
            self.notify("TOCEntry", (0, escape(f.getPlainText()), self.page))

def number(canvas, doc):
    canvas.setFont("Times-Roman", 10); canvas.drawCentredString(A4[0] / 2, 10 * mm, str(doc.page))

def pdf(p, secs):
    out = io.BytesIO(); s = getSampleStyleSheet()
    body = s["BodyText"]; body.fontName = "Times-Roman"; body.fontSize = p["size"]
    body.leading = p["size"] * p["spacing"]; body.alignment = 4   # justified
    flow = [Spacer(1, 150), Paragraph(escape(p["title"]), s["Title"]), Paragraph(escape(p["author"]), s["Title"]),
            PageBreak(), Paragraph("Contents", s["Title"]), TableOfContents()]
    for i, (name, text) in enumerate(secs, 1):
        flow += [PageBreak(), Paragraph(f"{i}. {name}", s["Heading1"])]
        flow += [Paragraph(escape(t), body) for t in text.split("\n") if t.strip()]
    m = p["margin"] * mm
    Report(out, pagesize=A4, leftMargin=m, rightMargin=m, topMargin=m, bottomMargin=m).multiBuild(flow, onLaterPages=number)
    return out.getvalue()

def docx(p, secs):
    d = Document(); st = d.styles["Normal"]
    st.font.name = "Times New Roman"; st.font.size = Pt(p["size"]); st.paragraph_format.line_spacing = p["spacing"]
    for side in ("left", "right", "top", "bottom"): setattr(d.sections[0], side + "_margin", Mm(p["margin"]))
    d.add_heading(p["title"], 0); d.add_paragraph(p["author"])
    for name, text in secs:
        d.add_page_break(); d.add_heading(name, 1)
        for t in text.split("\n"): d.add_paragraph(t)
    out = io.BytesIO(); d.save(out); return out.getvalue()

def tex(p, secs):
    special = {c: "\\" + c for c in "&%$#_{}"}
    special.update({"\\": r"\textbackslash{}", "~": r"\textasciitilde{}", "^": r"\textasciicircum{}"})
    e = lambda t: "".join(special.get(c, c) for c in t)
    body = "".join(f"\\section{{{e(n)}}}\n{e(t)}\n\n" for n, t in secs)
    return (f"\\documentclass[{p['size']}pt,a4paper]{{article}}\n\\usepackage[margin={p['margin']}mm]{{geometry}}\n"
            f"\\usepackage{{setspace}}\n\\setstretch{{{p['spacing']}}}\n\\title{{{e(p['title'])}}}\n\\author{{{e(p['author'])}}}\n"
            f"\\begin{{document}}\n\\maketitle\n\\tableofcontents\n\\newpage\n{body}\\end{{document}}\n").encode()

def pptx(p, secs):
    """Summary deck: first lines of each section."""
    from pptx import Presentation
    deck = Presentation()
    first = deck.slides.add_slide(deck.slide_layouts[0])
    first.shapes.title.text, first.placeholders[1].text = p["title"], p["author"]
    for name, text in secs:
        s = deck.slides.add_slide(deck.slide_layouts[1]); s.shapes.title.text = name
        lines = [t for t in text.split("\n") if t.strip()][:5]
        s.placeholders[1].text = "\n".join(t[:160] for t in lines)
    out = io.BytesIO(); deck.save(out); return out.getvalue()

def compile_tex(source):
    """Compile raw LaTeX in a temporary folder with file access restricted."""
    import os, shutil, subprocess, tempfile
    engine = shutil.which("tectonic") or shutil.which("xelatex") or shutil.which("pdflatex")
    if not engine or os.getenv("LATEX") == "0":
        raise ValueError("LaTeX preview needs Tectonic, MiKTeX or TeX Live on this computer.")
    with tempfile.TemporaryDirectory() as d:
        with open(os.path.join(d, "main.tex"), "w", encoding="utf-8") as f: f.write(source)
        flags = ["--untrusted"] if "tectonic" in engine else ["-no-shell-escape", "-interaction=nonstopmode", "-halt-on-error"]
        r = subprocess.run([engine, *flags, "main.tex"], cwd=d, capture_output=True, timeout=90,
                           env={**os.environ, "openin_any": "p", "openout_any": "p"})
        out = os.path.join(d, "main.pdf")
        if r.returncode or not os.path.exists(out):
            raise ValueError(r.stdout.decode(errors="ignore")[-600:])
        with open(out, "rb") as f: return f.read()
