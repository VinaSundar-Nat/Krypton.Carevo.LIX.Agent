"""LinkedIn job extraction service."""

from typing import Any

from common.browsersession import BrowserBaseSession
from common.extractorconfig import BrowserBaseCredentials
from ..model.linkedin import SearchCriteria, LinkedInCredentials
from .auth import LinkedInAuthenticator
from .search import LinkedInJobSearch
from .extractor import LinkedInJobExtractor


class LinkedInJobService:
    """Main service coordinating LinkedIn job extraction."""
    
    def __init__(self,
                 linkedin_credentials: LinkedInCredentials,
                 browserbase_credentials: BrowserBaseCredentials):
        self.credentials = linkedin_credentials
        self.browserbase_credentials = browserbase_credentials
        
        if not self.browserbase_credentials.api_key or not self.browserbase_credentials.project_id:
            raise ValueError("BrowserBase credentials not found in configuration")
    
    def search_jobs(self, criteria: SearchCriteria, max_jobs: int = 10) -> dict[str, Any]:
        """
        Search for jobs on LinkedIn.
        
        Args:
            criteria: Search criteria object
            max_jobs: Maximum number of jobs to extract
            
        Returns:
            Dictionary with extraction results
        """
        try:
            with BrowserBaseSession(
                self.browserbase_credentials.api_key,
                self.browserbase_credentials.project_id
            ) as session:
                # Login
                authenticator = LinkedInAuthenticator(self.credentials)
                authenticator.login(session)
                
                # Search
                search = LinkedInJobSearch(criteria)
                search.execute_search(session)
                
                # Extract
                extractor = LinkedInJobExtractor(max_jobs=max_jobs)
                jobs = extractor.extract_jobs(session.get_page())
            
            return {
                "status": "success",
                "job_count": len(jobs),
                "jobs": [job.to_dict() for job in jobs],
                "search_criteria": {
                    "job_title": criteria.job_title,
                    "job_type": criteria.job_type,
                    "workplace_type": criteria.workplace_type
                }
            }
            
        except Exception as e:
            return {
                "status": "error",
                "error": str(e),
                "job_count": 0,
                "jobs": []
            }
