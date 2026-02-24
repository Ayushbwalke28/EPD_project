"""
Generate ATS-friendly DOCX resume from optimized text.
Uses python-docx with clean layout, no tables/graphics, standard fonts.
"""
import re
import io
from typing import BinaryIO

from docx import Document
from docx.shared import Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH


def _split_into_sections(text: str) -> dict:
    """
    Heuristically split resume text into sections by common headings.
    """
    section_keywords = [
        "summary", "objective", "experience", "work history", "education",
        "skills", "certifications", "projects", "achievements", "technical skills"
    ]
    lines = text.split("\n")
    sections = {"Header": []}
    current = "Header"
    for line in lines:
        stripped = line.strip()
        if not stripped:
            continue
        lower = stripped.lower()
        matched = None
        for kw in section_keywords:
            if lower.startswith(kw) or lower == kw or lower.startswith(kw + ":"):
                matched = kw.capitalize()
                break
        if matched:
            current = matched
            if current not in sections:
                sections[current] = []
            # Optionally add heading as first line
            sections[current].append(stripped)
        else:
            if current not in sections:
                sections[current] = []
            sections[current].append(stripped)
    return sections


def _is_likely_heading(line: str) -> bool:
    """Simple heuristic: short line or ends with colon."""
    s = line.strip()
    if not s:
        return False
    if s.endswith(":"):
        return True
    if len(s) < 50 and len(s.split()) <= 6:
        return True
    return False


def generate_docx(optimized_resume: str) -> bytes:
    """
    Create a DOCX file from optimized resume text. Clean layout, ATS-friendly.
    Returns file content as bytes.
    """
    doc = Document()
    style = doc.styles["Normal"]
    style.font.name = "Calibri"
    style.font.size = Pt(11)

    sections = _split_into_sections(optimized_resume)

    for section_name, lines in sections.items():
        if not lines:
            continue
        # Section heading
        heading = doc.add_heading(section_name, level=1)
        heading.alignment = WD_ALIGN_PARAGRAPH.LEFT
        for line in lines:
            line = line.strip()
            if not line:
                continue
            # Skip duplicate heading line if we already added section title
            if section_name != "Header" and line.lower().startswith(section_name.lower()):
                continue
            if _is_likely_heading(line) and section_name != "Header":
                p = doc.add_paragraph()
                p.add_run(line).bold = True
                p.paragraph_format.space_before = Pt(6)
            else:
                doc.add_paragraph(line)
        doc.add_paragraph()  # spacing after section

    buffer = io.BytesIO()
    doc.save(buffer)
    buffer.seek(0)
    return buffer.getvalue()
