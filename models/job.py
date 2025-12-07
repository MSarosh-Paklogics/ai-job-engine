"""
Job data models using Pydantic for validation and serialization.
"""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class Job(BaseModel):
    """
    Standardized job model for all job sources.
    """
    id: str = Field(..., description="Unique job identifier")
    title: str = Field(..., description="Job title")
    company: str = Field(..., description="Company name")
    location: str = Field(..., description="Job location (e.g., 'Remote - USA')")
    candidate_location_requirement: str = Field(
        ..., 
        description="Where candidates must be located (e.g., 'USA Only', 'Worldwide')"
    )
    employment_type: str = Field(
        default="Full-time", 
        description="Employment type (full-time, part-time, contract)"
    )
    salary_min: Optional[float] = Field(None, description="Minimum salary")
    salary_max: Optional[float] = Field(None, description="Maximum salary")
    salary_currency: str = Field(default="USD", description="Salary currency")
    source: str = Field(..., description="Job board source (jobicy, remotive, etc.)")
    posted_at: str = Field(..., description="Job posting date")
    url: str = Field(..., description="Original job posting URL")
    tags: List[str] = Field(default_factory=list, description="Skills and technologies")
    description: str = Field(default="", description="Short job description")

    class Config:
        json_schema_extra = {
            "example": {
                "id": "jobicy_12345",
                "title": "Senior AI Engineer",
                "company": "TechCorp",
                "location": "Remote - USA",
                "candidate_location_requirement": "USA Only",
                "employment_type": "Full-time",
                "salary_min": 120000,
                "salary_max": 180000,
                "salary_currency": "USD",
                "source": "jobicy",
                "posted_at": "2025-12-06",
                "url": "https://example.com/job/12345",
                "tags": ["python", "machine learning", "tensorflow"],
                "description": "We are looking for an experienced AI engineer..."
            }
        }


class JobSearchRequest(BaseModel):
    """
    Request model for job search endpoint.
    """
    keywords: List[str] = Field(..., description="List of keywords to search for")
    limit: int = Field(default=50, description="Maximum jobs per keyword")
    max_hours_old: Optional[int] = Field(None, description="Maximum age of jobs in hours")


class JobSearchResponse(BaseModel):
    """
    Response model for job search endpoint.
    """
    total_jobs: int = Field(..., description="Total number of jobs found")
    unique_jobs: int = Field(..., description="Number of unique jobs after deduplication")
    jobs: List[Job] = Field(..., description="List of job objects")
    breakdown: dict = Field(..., description="Jobs breakdown by keyword")
