"""LinkedIn job extraction operations."""

from typing import List, Optional
from playwright.sync_api import Page
from model.linkedin import JobListing


class LinkedInJobExtractor:
    """Extracts job information from LinkedIn search results."""
    
    def __init__(self, max_jobs: int = 10):
        self.max_jobs = max_jobs
    
    def extract_jobs(self, page: Page) -> List[JobListing]:
        """Extract job listings from search results page."""
        jobs = []
        job_cards = page.query_selector_all('li.jobs-search-results__list-item')
        
        for idx, job_card in enumerate(job_cards[:self.max_jobs]):
            try:
                job = self._extract_single_job(page, job_card, idx)
                if job:
                    jobs.append(job)
            except Exception as e:
                print(f"Error extracting job {idx + 1}: {e}")
                continue
        
        return jobs
    
    def _extract_single_job(self, page: Page, job_card, index: int) -> Optional[JobListing]:
        """Extract information from a single job listing."""
        job_card.click()
        page.wait_for_timeout(2000)
        
        return JobListing(
            position=index + 1,
            title=self._extract_text(page, 'h1.job-details-jobs-unified-top-card__job-title'),
            company=self._extract_text(page, 'a.job-details-jobs-unified-top-card__company-name'),
            location=self._extract_text(page, 'span.job-details-jobs-unified-top-card__bullet'),
            description=self._extract_text(page, 'div.jobs-description-content__text', max_length=500),
            posted_date=self._extract_text(page, 'span.job-details-jobs-unified-top-card__posted-date'),
            job_type=self._extract_job_type(page),
            job_model=self._extract_job_model(page),
            job_url=page.url
        )
    
    @staticmethod
    def _extract_job_type(page: Page) -> str:
        """Extract job type from the fit-level-preferences buttons.
        
        LinkedIn renders workplace type (On-site, Remote, Hybrid) and job type
        (Full-time, Part-time, Contract, etc.) as separate buttons inside the
        same div.  We distinguish them by matching against known job-type values.
        """
        KNOWN_JOB_TYPES = {
            "full-time", "part-time", "contract",
            "temporary", "internship", "volunteer", "other"
        }
        buttons = page.query_selector_all(
            'div.job-details-fit-level-preferences button'
        )
        for btn in buttons:
            text = btn.inner_text().strip()
            if text.lower() in KNOWN_JOB_TYPES:
                return text
        return ""

    @staticmethod
    def _extract_job_model(page: Page) -> str:
        """Extract workplace model (On-site, Remote, Hybrid) from the fit-level-preferences buttons."""
        KNOWN_JOB_MODELS = {"on-site", "remote", "hybrid"}
        buttons = page.query_selector_all(
            'div.job-details-fit-level-preferences button'
        )
        for btn in buttons:
            text = btn.inner_text().strip()
            if text.lower() in KNOWN_JOB_MODELS:
                return text
        return ""

    @staticmethod
    def _extract_text(page: Page, selector: str, max_length: Optional[int] = None) -> str:
        """Extract text from element by selector."""
        element = page.query_selector(selector)
        if not element:
            return ""
        
        text = element.inner_text().strip()
        
        if max_length and len(text) > max_length:
            return text[:max_length]
        
        return text
