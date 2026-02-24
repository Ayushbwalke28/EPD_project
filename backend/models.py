"""
Pydantic models for API request/response validation.
"""
from pydantic import BaseModel, Field
from typing import List, Optional


class UploadResumeResponse(BaseModel):
    """Response from resume upload endpoint."""
    resume_text: str = Field(..., description="Extracted and cleaned resume text")
    keywords: List[str] = Field(..., description="Extracted keywords from resume")


class AnalyzeRequest(BaseModel):
    """Request body for resume analysis."""
    resume_text: str = Field(..., min_length=1, description="Resume text content")
    job_description: str = Field(..., min_length=1, description="Job description text")


class AnalyzeResponse(BaseModel):
    """Response from analyze endpoint."""
    ats_score: float = Field(..., ge=0, le=100, description="ATS compatibility score (0-100)")
    matched_keywords: List[str] = Field(..., description="Keywords found in both resume and JD")
    missing_keywords: List[str] = Field(..., description="JD keywords not found in resume")


class OptimizeRequest(BaseModel):
    """Request body for resume optimization."""
    resume_text: str = Field(..., min_length=1, description="Original resume text")
    job_description: str = Field(..., min_length=1, description="Job description text")
    missing_keywords: List[str] = Field(default_factory=list, description="Keywords to incorporate")


class OptimizeResponse(BaseModel):
    """Response from optimize endpoint."""
    optimized_resume: str = Field(..., description="Improved resume content from LLM")


class GenerateRequest(BaseModel):
    """Request body for resume file generation."""
    optimized_resume: str = Field(..., min_length=1, description="Optimized resume text to convert to DOCX")
