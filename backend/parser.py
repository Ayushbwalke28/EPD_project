"""
Resume parser for PDF and DOCX files.
Extracts and cleans text from uploaded documents.
"""
import re
import io
from pathlib import Path
from typing import Tuple

import fitz  # PyMuPDF
from docx import Document as DocxDocument


ALLOWED_EXTENSIONS = {".pdf", ".docx"}
MAX_FILE_SIZE_MB = 10


def clean_text(text: str) -> str:
    """
    Remove extra whitespace, special characters, and normalize text.
    """
    if not text or not text.strip():
        return ""
    # Replace multiple whitespace (spaces, tabs, newlines) with single space
    text = re.sub(r"\s+", " ", text)
    # Remove control characters and excessive punctuation
    text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", "", text)
    # Strip and return
    return text.strip()


def parse_pdf(file_content: bytes, filename: str) -> str:
    """
    Extract text from PDF using PyMuPDF (fitz).
    """
    try:
        doc = fitz.open(stream=file_content, filetype="pdf")
        parts = []
        for page in doc:
            parts.append(page.get_text())
        doc.close()
        raw = "\n".join(parts)
        return clean_text(raw)
    except Exception as e:
        raise ValueError(f"Failed to parse PDF: {str(e)}") from e


def parse_docx(file_content: bytes, filename: str) -> str:
    """
    Extract text from DOCX using python-docx.
    """
    try:
        doc = DocxDocument(io.BytesIO(file_content))
        parts = [p.text for p in doc.paragraphs]
        # Also extract text from tables if any
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    parts.append(cell.text)
        raw = "\n".join(parts)
        return clean_text(raw)
    except Exception as e:
        raise ValueError(f"Failed to parse DOCX: {str(e)}") from e


def get_extension(filename: str) -> str:
    """Get lowercase file extension including dot."""
    return Path(filename).suffix.lower()


def parse_resume(content, filename):
    try:
        import io

        if filename.endswith(".txt"):
            return content.decode("utf-8")

        elif filename.endswith(".pdf"):
            import pdfplumber

            text = ""
            with pdfplumber.open(io.BytesIO(content)) as pdf:
                for page in pdf.pages[:2]:  # limit for safety
                    text += page.extract_text() or ""

            return text

        elif filename.endswith(".docx"):
            from docx import Document

            doc = Document(io.BytesIO(content))
            return "\n".join([p.text for p in doc.paragraphs])

        else:
            raise ValueError("Unsupported file type")

    except Exception as e:
        raise Exception(f"Error parsing file: {str(e)}")