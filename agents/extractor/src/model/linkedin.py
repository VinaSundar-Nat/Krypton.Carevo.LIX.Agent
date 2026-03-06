"""Data models for LinkedIn job extraction."""

from dataclasses import dataclass

@dataclass
class JobListing:
    """Represents a single job listing."""
    position: int
    title: str
    company: str
    location: str
    description: str
    posted_date: str
    job_url: str
    job_type: str
    job_model: str

    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return {
            "position": self.position,
            "title": self.title,
            "company": self.company,
            "location": self.location,
            "description": self.description,
            "posted_date": self.posted_date,
            "job_url": self.job_url,
            "job_type": self.job_type,
            "job_model": self.job_model,
        }


@dataclass
class SearchCriteria:
    """Search parameters for job extraction."""
    job_title: str
    past_hours: int = 24


@dataclass
class LinkedInCredentials:
    """LinkedIn login credentials."""
    email: str
    password: str   
    

@dataclass
class SearchCriteria:
    """Search parameters for job extraction."""
    job_title: str
    past_hours: int = 24
    job_type: str = "Full-time"  # e.g., Full-time, Part-time, Contract, Internship
    workplace_type: str = "Remote"  # e.g., Remote, On-site, Hybrid
