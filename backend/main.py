"""
FastAPI backend for Smart Resume Builder.
Endpoints: upload-resume, analyze, optimize, generate.
"""
import os
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response

from dotenv import load_dotenv

# Load .env from project root (parent of backend/) when running from backend/
_env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(_env_path)
load_dotenv()

from models import (
    AnalyzeRequest,
    AnalyzeResponse,
    OptimizeRequest,
    OptimizeResponse,
    GenerateRequest,
    UploadResumeResponse,
)
from parser import parse_resume, get_extension, ALLOWED_EXTENSIONS
from ats_engine import extract_keywords, analyze_resume
from llm_engine import optimize_resume as llm_optimize
from resume_generator import generate_docx

app = FastAPI(
    title="Smart Resume Builder API",
    description="ATS optimization and job description matching",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

MAX_UPLOAD_MB = 10


@app.get("/")
def root():
    return {"message": "Smart Resume Builder API", "docs": "/docs"}


@app.post("/upload-resume", response_model=UploadResumeResponse)
async def upload_resume(file: Optional[UploadFile] = File(...)):
    """Accept PDF or DOCX, extract text and keywords."""
    if not file or not file.filename:
        raise HTTPException(status_code=400, detail="No file provided")
    ext = get_extension(file.filename)
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported format. Allowed: {', '.join(ALLOWED_EXTENSIONS)}",
        )
    content = await file.read()
    if len(content) > MAX_UPLOAD_MB * 1024 * 1024:
        raise HTTPException(
            status_code=400,
            detail=f"File too large. Max size: {MAX_UPLOAD_MB} MB",
        )
    try:
        resume_text = parse_resume(content, file.filename)
    except ValueError as e:
        raise HTTPException(status_code=500, detail=f"Parsing failed: {str(e)}")
    if not resume_text.strip():
        raise HTTPException(status_code=400, detail="No text could be extracted from the file")
    keywords = extract_keywords(resume_text)
    return UploadResumeResponse(resume_text=resume_text, keywords=keywords)


@app.post("/analyze", response_model=AnalyzeResponse)
async def analyze(req: AnalyzeRequest):
    """Compare resume with job description and return ATS score, matched/missing keywords."""
    if not req.job_description.strip():
        raise HTTPException(status_code=400, detail="Job description cannot be empty")
    if not req.resume_text.strip():
        raise HTTPException(status_code=400, detail="Resume text cannot be empty")
    try:
        score, matched, missing = analyze_resume(req.resume_text, req.job_description)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")
    return AnalyzeResponse(
        ats_score=score,
        matched_keywords=matched,
        missing_keywords=missing,
    )


@app.post("/optimize", response_model=OptimizeResponse)
async def optimize(req: OptimizeRequest):
    """Use LLM to improve resume with action verbs, quantification, and missing keywords."""
    if not req.resume_text.strip():
        raise HTTPException(status_code=400, detail="Resume text cannot be empty")
    try:
        optimized = llm_optimize(
            req.resume_text,
            req.job_description,
            req.missing_keywords,
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except RuntimeError as e:
        raise HTTPException(status_code=502, detail=str(e))
    return OptimizeResponse(optimized_resume=optimized)


@app.post("/generate")
async def generate(req: GenerateRequest):
    """Generate downloadable DOCX from optimized resume text."""
    if not req.optimized_resume.strip():
        raise HTTPException(status_code=400, detail="Optimized resume text cannot be empty")
    try:
        docx_bytes = generate_docx(req.optimized_resume)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Generation failed: {str(e)}")
    return Response(
        content=docx_bytes,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        headers={"Content-Disposition": "attachment; filename=optimized_resume.docx"},
    )
