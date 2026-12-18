"""Multi-input file parsing: PDF, DOCX, TXT, code, ZIP, audio."""
import io, zipfile
from pypdf import PdfReader
from docx import Document

TEXT_EXTENSIONS = (
    ".txt", ".md", ".py", ".js", ".java", ".html", ".css",
    ".c", ".cpp", ".json", ".csv", ".log", ".ini", ".xml",
)


def read_single(name, data):
    """Extract text from a single uploaded file."""
    n = name.lower()
    if n.endswith(TEXT_EXTENSIONS):
        return data.decode("utf-8", "ignore")
    if n.endswith(".pdf"):
        return "\n".join(p.extract_text() or "" for p in PdfReader(io.BytesIO(data)).pages)
    if n.endswith(".docx"):
        return "\n".join(p.text for p in Document(io.BytesIO(data)).paragraphs)
    if n.endswith(".zip"):
        return read_zip(data)
    raise ValueError("Unsupported file type: " + name)


def read_zip(data):
    """Read text files from a ZIP archive in memory (no disk extraction)."""
    z = zipfile.ZipFile(io.BytesIO(data))
    parts = []
    count = 0
    for info in z.infolist():
        if count >= 40:
            break
        if info.filename.lower().endswith(TEXT_EXTENSIONS) and info.file_size < 200_000:
            try:
                content = read_single(info.filename, z.read(info))
                parts.append(f"--- {info.filename}\n{content}")
                count += 1
            except Exception:
                continue
    return "\n\n".join(parts)


def read_multiple(files):
    """Read a list of (filename, data) tuples and return combined text with headers."""
    parts = []
    for fname, fdata in files:
        try:
            text = read_single(fname, fdata)
            parts.append(f"[{fname}]\n{text[:50000]}")
        except Exception as ex:
            parts.append(f"[{fname}]\n<<Could not read: {ex}>>")
    return "\n\n".join(parts)
