"""Multi-format export: PDF, DOCX, PPTX, LaTeX source."""
import io, re
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, PageBreak, Spacer,
)
from reportlab.platypus.tableofcontents import TableOfContents
from xml.sax.saxutils import escape
from docx import Document
from docx.shared import Pt, Mm
from pptx import Presentation
from pptx.util import Inches


def escape_latex(text):
    special = {c: "\\" + c for c in "&%$#_{}"}
    special.update({"\\": r"\textbackslash{}", "~": r"\textasciitilde{}", "^": r"\textasciicircum{}"})
    return "".join(special.get(c, c) for c in text)


def generate_pdf(project, sections, formatting=None):
    """Generate PDF with reportlab using project/formatting settings."""
    size = project.get("size", 12)
    spacing = project.get("spacing", 1.5)
    margin = project.get("margin", 25)
    alignment_map = {
        "left": 0, "center": 1, "right": 2, "justified": 4,
    }
    alignment = alignment_map.get(
        (formatting or {}).get("alignment", project.get("alignment", "justified")), 4
    )

    out = io.BytesIO()
    styles = getSampleStyleSheet()
    body = styles["BodyText"]
    body.fontName = "Times-Roman"
    body.fontSize = size
    body.leading = size * spacing
    body.alignment = alignment

    flow = [
        Spacer(1, 150),
        Paragraph(escape(project.get("title", "Report")), styles["Title"]),
        Paragraph(escape(project.get("author", "")), styles["Title"]),
        PageBreak(),
        Paragraph("Contents", styles["Title"]),
        TableOfContents(),
    ]
    for i, (name, text) in enumerate(sections, 1):
        flow.append(PageBreak())
        flow.append(Paragraph(f"{i}. {escape(name)}", styles["Heading1"]))
        for para in text.split("\n"):
            if para.strip():
                flow.append(Paragraph(escape(para), body))

    m = margin * mm
    doc = SimpleDocTemplate(
        out, pagesize=A4,
        leftMargin=m, rightMargin=m, topMargin=m, bottomMargin=m,
    )
    doc.multiBuild(flow)
    return out.getvalue()


def generate_docx(project, sections, formatting=None):
    """Generate Word document."""
    size = project.get("size", 12)
    spacing = project.get("spacing", 1.5)
    margin = project.get("margin", 25)

    doc = Document()
    st = doc.styles["Normal"]
    st.font.name = "Times New Roman"
    st.font.size = Pt(size)
    st.paragraph_format.line_spacing = spacing
    for side in ("left", "right", "top", "bottom"):
        setattr(doc.sections[0], side + "_margin", Mm(margin))

    doc.add_heading(project.get("title", "Report"), 0)
    doc.add_paragraph(project.get("author", ""))
    for name, text in sections:
        doc.add_page_break()
        doc.add_heading(name, 1)
        for t in text.split("\n"):
            if t.strip():
                doc.add_paragraph(t)

    out = io.BytesIO()
    doc.save(out)
    return out.getvalue()


def generate_pptx(project, sections):
    """Generate PowerPoint summary deck."""
    deck = Presentation()
    first = deck.slides.add_slide(deck.slide_layouts[0])
    first.shapes.title.text = project.get("title", "Report")
    first.placeholders[1].text = project.get("author", "")

    for name, text in sections:
        s = deck.slides.add_slide(deck.slide_layouts[1])
        s.shapes.title.text = name
        lines = [t for t in text.split("\n") if t.strip()][:5]
        s.placeholders[1].text = "\n".join(t[:160] for t in lines)

    out = io.BytesIO()
    deck.save(out)
    return out.getvalue()


def generate_latex(project, sections, formatting=None):
    """Generate LaTeX source honoring project/formatting settings."""
    size = project.get("size", 12)
    margin = project.get("margin", 25)
    spacing = project.get("spacing", 1.5)
    alignment = (formatting or {}).get("alignment", "justified")

    align_pkg = ""
    if alignment == "justified":
        align_pkg = "\\usepackage{ragged2e}\\justifying"
    elif alignment == "center":
        align_pkg = "\\begin{center}"
    elif alignment == "right":
        align_pkg = "\\begin{flushright}"
    else:
        align_pkg = "\\begin{flushleft}"

    body = ""
    for name, text in sections:
        body += f"\\section{{{escape_latex(name)}}}\n{escape_latex(text)}\n\n"

    latex = (
        f"\\documentclass[{size}pt,a4paper]{{article}}\n"
        f"\\usepackage[margin={margin}mm]{{geometry}}\n"
        f"\\usepackage{{setspace}}\n\\setstretch{{{spacing}}}\n"
        f"{align_pkg}\n"
        f"\\title{{{escape_latex(project.get('title','Report'))}}}\n"
        f"\\author{{{escape_latex(project.get('author',''))}}}\n"
        f"\\begin{{document}}\n\\maketitle\n\\tableofcontents\n\\newpage\n"
        f"{body}"
        f"{'\\end{center}\\end{flushright}\\end{flushleft}' if alignment != 'justified' else ''}\n"
        f"\\end{{document}}\n"
    )
    return latex.encode()
