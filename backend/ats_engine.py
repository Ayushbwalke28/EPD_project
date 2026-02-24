"""
ATS (Applicant Tracking System) engine: keyword extraction and compatibility scoring.
Uses spaCy for NLP-based keyword extraction.
"""
from typing import List, Tuple

# Lazy load spacy to avoid import errors if model not downloaded
_nlp = None


def _get_nlp():
    global _nlp
    if _nlp is None:
        try:
            import spacy
            _nlp = spacy.load("en_core_web_sm")
        except OSError:
            import spacy
            from spacy.cli import download
            download("en_core_web_sm")
            _nlp = spacy.load("en_core_web_sm")
    return _nlp


def extract_keywords(text):
    # Simple keyword extraction (no spacy)
    words = text.lower().split()
    
    # remove common words
    stopwords = ["the", "and", "is", "in", "to", "of", "a", "for"]
    
    keywords = [w for w in words if w not in stopwords and len(w) > 3]
    
    return list(set(keywords))[:20]


def compute_ats_score(
    resume_keywords: List[str], jd_keywords: List[str]
) -> Tuple[float, List[str], List[str]]:
    """
    Compare JD keywords with resume keywords.
    Returns: (score 0-100, matched_keywords, missing_keywords)
    """
    resume_set = {k.lower() for k in resume_keywords}
    jd_set = {k.lower() for k in jd_keywords}

    if not jd_set:
        return 0.0, [], []

    matched = list(resume_set & jd_set)
    missing = list(jd_set - resume_set)

    # Score = (matching / total JD keywords) * 100
    score = (len(matched) / len(jd_set)) * 100.0
    return round(score, 2), matched, missing


def analyze_resume(resume_text: str, job_description: str) -> Tuple[float, List[str], List[str]]:
    """
    Extract keywords from both texts and compute ATS score.
    """
    resume_kw = extract_keywords(resume_text)
    jd_kw = extract_keywords(job_description)
    return compute_ats_score(resume_kw, jd_kw)
