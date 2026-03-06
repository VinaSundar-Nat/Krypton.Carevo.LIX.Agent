"""Pydantic models for skill/salary extraction results."""

from typing import List, Optional

from pydantic import BaseModel, Field


class SalaryRange(BaseModel):
    """Salary range extracted from a job description."""

    min: Optional[float] = None
    max: Optional[float] = None
    currency: str = "USD"
    # Normalised period – 'year' by default; may be 'month' or 'hour' if stated
    period: str = "year"


class SkillExtractionResult(BaseModel):
    """Raw LLM extraction output for a single job description."""

    skills: List[str] = Field(default_factory=list)
    salary_range: SalaryRange = Field(default_factory=SalaryRange)
    # Keep the verbatim LLM response to support debugging / re-parsing
    raw_response: str = ""


class TransformedJob(BaseModel):
    """A job listing enriched with LLM-extracted skills and salary range."""

    # --- raw fields from the extractor's JobListing ---
    position: int
    title: str
    company: str
    location: str
    description: str
    posted_date: str
    job_url: str
    job_type: str
    job_model: str

    # --- enriched fields ---
    skills: List[str] = Field(default_factory=list)
    salary_range: SalaryRange = Field(default_factory=SalaryRange)
