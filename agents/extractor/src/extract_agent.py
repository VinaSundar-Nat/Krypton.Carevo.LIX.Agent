"""LinkedIn Job Extractor Agent using BrowserBase."""

from typing import AsyncGenerator, ClassVar, Type

from dotenv import load_dotenv

from google.adk.agents import BaseAgent, InvocationContext, Event
from linkedin.service import LinkedInJobService
from common.extractorconfig import ExtractorConfig

# Load environment variables (for local development)
load_dotenv()

AGENT_INSTRUCTION = """
You are a specialized agent that extracts job information from LinkedIn.
Your task is to search for jobs based on given criteria and extract detailed information
including title, company, location, description, and posting date.
Use the provided tool to perform the extraction. 
Be sure to specify the search criteria
such as job title, job type, workplace type, and maximum number of jobs to extract.
Defaults for job type is 'Full-time', workplace type is 'Remote', and maximum number of jobs is 10 if not specified.
"""


class LinkedInJobExtractorAgent(BaseAgent):
    config_type: ClassVar[Type[ExtractorConfig]] = ExtractorConfig
    
    def __init__(
        self,
        description: str = "Agent to extract job postings from LinkedIn based on search criteria",
        instruction: str = AGENT_INSTRUCTION,
        **kwargs
    ):
        super().__init__(
            description=description,
            instruction=instruction,
            **kwargs
        )

    async def _run_async_impl(self, ctx: InvocationContext) -> AsyncGenerator[Event, None]:
        # Get credentials as objects
        linkedin_creds = self.config.get_linkedin_credentials()
        browserbase_creds = self.config.get_browserbase_credentials()
        
        # Initialize service with credential objects
        job_service = LinkedInJobService(
            linkedin_credentials=linkedin_creds,
            browserbase_credentials=browserbase_creds
        )

        # Get search criteria from input or use defaults
        job_title = ctx.input.get("job_title", self.config.default_job_title or "senior software engineer")
        max_jobs = ctx.input.get("max_jobs", self.config.default_max_jobs or 10)
        
        search_criteria = self.config.get_default_search_criteria(job_title)

        # Extract jobs using the service
        result = job_service.search_jobs(search_criteria, max_jobs=max_jobs)

        ctx.session.state["linkedin_output"] = result

        # Yield the extracted jobs as an event
        yield Event(type="jobs_extracted", data=result)

