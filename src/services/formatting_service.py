"""Formatting analysis from official PDF/DOCX templates."""
import re
from src.services.file_service import read_single


def analyze_formatting_pdf(name, data):
    """Analyze an official formatting document and return extracted specs.
    
    Extracts:
    - font_size candidates (pt)
    - line_spacing candidates
    - margin candidates (mm)
    - text_alignment (justified/left/center/right)
    - font_family hints
    - section outline candidates
    - colors (basic hex detection from text is limited; returns placeholder)
    """
    text = read_single(name, data)
    analysis = {
        "source_file": name,
        "font_size": 12,
        "spacing": 1.5,
        "margin": 25,
        "alignment": "justified",
        "font_family": "Times New Roman",
        "outline": "",
        "raw_text_preview": text[:2000],
    }

    # Font size detection (e.g., "12 pt", "12pt", "font-size: 12")
    size_match = re.search(r"(\d{1,2})\s*(?:pt|points?)", text, re.IGNORECASE)
    if size_match:
        val = int(size_match.group(1))
        if 8 <= val <= 72:
            analysis["font_size"] = val

    # Line spacing detection (e.g., "1.5", "double", "single")
    if re.search(r"\bdouble\b", text, re.IGNORECASE):
        analysis["spacing"] = 2.0
    elif re.search(r"\bsingle\b", text, re.IGNORECASE):
        analysis["spacing"] = 1.0
    else:
        space_match = re.search(r"(\d\.\d)\s*(?:spacing|line spacing)", text, re.IGNORECASE)
        if space_match:
            analysis["spacing"] = float(space_match.group(1))

    # Margin detection (e.g., "25 mm", "1 inch", "margin: 25mm")
    margin_match = re.search(r"(\d{1,3})\s*(?:mm|millimeter)", text, re.IGNORECASE)
    if margin_match:
        analysis["margin"] = int(margin_match.group(1))
    elif re.search(r"\b1\s*inch\b", text, re.IGNORECASE):
        analysis["margin"] = 25  # approx 25.4mm

    # Alignment detection
    if re.search(r"\bcenter\b", text, re.IGNORECASE):
        analysis["alignment"] = "center"
    elif re.search(r"\bright\b", text, re.IGNORECASE):
        analysis["alignment"] = "right"
    elif re.search(r"\bleft\b", text, re.IGNORECASE):
        analysis["alignment"] = "left"
    else:
        analysis["alignment"] = "justified"

    # Section outline extraction (lines that look like section headings)
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    possible_sections = [
        l for l in lines
        if any(k in l.lower() for k in [
            "abstract", "introduction", "methodology", "implementation",
            "results", "conclusion", "problem statement", "references"
        ])
    ][:12]
    if possible_sections:
        analysis["outline"] = "\n".join(possible_sections)

    return analysis


def apply_formatting_to_project(project_id, analysis):
    """Store formatting analysis and update project settings accordingly."""
    from src import models
    updates = {
        "size": analysis.get("font_size", 12),
        "spacing": analysis.get("spacing", 1.5),
        "margin": analysis.get("margin", 25),
        "outline": analysis.get("outline", ""),
    }
    models.update_project(project_id, updates)
    models.save_formatting_analysis(project_id, analysis)
    return updates
