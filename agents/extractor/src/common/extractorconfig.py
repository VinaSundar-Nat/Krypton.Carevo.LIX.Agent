"""Configuration classes for the LinkedIn Job Extractor Agent."""

from dataclasses import dataclass
from typing import Optional

from agents.extractor.src.model.linkedin import LinkedInCredentials
from google.adk.agents import BaseAgentConfig


@dataclass
class BrowserBaseCredentials:
    """BrowserBase API credentials."""
    api_key: str
    project_id: str


class ExtractorConfig(BaseAgentConfig):
    """Configuration for LinkedIn Job Extractor Agent."""
    
    # LinkedIn credentials
    linkedin_email: str
    linkedin_password: str
    
    # BrowserBase credentials
    browserbase_api_key: str
    browserbase_project_id: str
    
    # Search criteria (optional, can be passed at runtime)
    default_job_title: Optional[str] = None
    default_job_type: str = "Full-time"
    default_workplace_type: str = "Remote"
    default_max_jobs: int = 10
    
    def get_linkedin_credentials(self) -> LinkedInCredentials:
        """Get LinkedIn credentials as an object."""
        from model.linkedin import LinkedInCredentials
        return LinkedInCredentials(
            email=self.linkedin_email,
            password=self.linkedin_password
        )
    
    def get_browserbase_credentials(self) -> BrowserBaseCredentials:
        """Get BrowserBase credentials as an object."""
        return BrowserBaseCredentials(
            api_key=self.browserbase_api_key,
            project_id=self.browserbase_project_id
        )
    
    def get_default_search_criteria(self, job_title: Optional[str] = None):
        """Get search criteria with defaults."""
        from model.linkedin import SearchCriteria
        return SearchCriteria(
            job_title=job_title or self.default_job_title or "",
            job_type=self.default_job_type,
            workplace_type=self.default_workplace_type
        )





 