"""LinkedIn job search operations."""
from playwright.sync_api import Page

from common.browsersession import BrowserSession
from model.linkedin import SearchCriteria


class LinkedInJobSearch:
    """Handles LinkedIn job search operations."""
    
    JOBS_SEARCH_URL = "https://www.linkedin.com/jobs/search"
    
    def __init__(self, criteria: SearchCriteria):
        self.criteria = criteria
    
    def execute_search(self, session: BrowserSession) -> None:
        """Execute job search with criteria."""
        page = session.get_page()
        
        # Navigate to jobs page
        session.navigate(self.JOBS_SEARCH_URL)
        
        # Enter search keyword
        search_input = page.wait_for_selector('[id*="jobs-search-box-keyword-id"]', timeout=10000)
        search_input.fill(self.criteria.job_title)
        
        # Apply date filter
        self._apply_date_filter(page)
        
        # Submit search
        search_input.press("Enter")
        page.wait_for_load_state("networkidle")
        page.wait_for_timeout(2000)
    
    def _apply_date_filter(self, page: Page) -> None:
        """Apply date posted filter."""
        try:
            page.click('button:has-text("Date posted")', timeout=5000)
            page.wait_for_timeout(1000)
            page.click('label:has-text("Past 24 hours")', timeout=5000)
            page.wait_for_timeout(1000)
        except Exception:
            # Filter not available, continue without it
            pass
