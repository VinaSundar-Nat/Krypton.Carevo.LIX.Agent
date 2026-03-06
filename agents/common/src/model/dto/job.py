from typing import Any, Dict, List, Optional
from enum import Enum
from pydantic import BaseModel, Field, computed_field

class JobType(str, Enum):
    FULL_TIME = "Full Time"
    PART_TIME = "Part Time"
    CONTRACT = "Contract"
    INTERN = "Intern"
    TEMPORARY = "Temporary"

class ConnectionType(str, Enum):
    ONSITE = "Onsite"
    REMOTE = "Remote"
    HYBRID = "Hybrid"

class View(BaseModel):
    """A view record for a job listing."""
    user_id: str
    view_date: str

class Job(BaseModel):
    """A job listing Data Transfer Object."""
    job_id: str 
    title: str
    description: str
    company: str
    location: str
    job_type: str 
    connection_type: str
    salary_range: Dict[str, Any]
    posted_date: str
    skills: List[str]
    views: List[View] = Field(default=[])
    source: str
    created_at: str
    updated_at: str
