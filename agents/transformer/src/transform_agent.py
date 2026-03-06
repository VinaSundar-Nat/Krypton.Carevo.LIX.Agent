"""LinkedIn Job Transformer Agent.

Reads raw job data produced by the extractor from session state, calls an LLM
(Claude 3.5 Haiku on Amazon Bedrock) to extract required skills and salary range
from each job description, and writes the enriched results back to session state.

Module layout (SOLID / KISS):
  transform_agent.py             ← BaseAgent subclass (mirrors LinkedInJobExtractorAgent)
  service/transformer_service.py ← core async extraction logic (TransformerService)
  model/extraction.py            ← Pydantic DTOs (SalaryRange, TransformedJob, …)
  prompt/templates.py            ← prompt builders
  common model/dto/transformer_config.py ← shared TransformerConfig (BaseAgentConfig)
"""

import logging
from typing import AsyncGenerator, ClassVar, Type

from dotenv import load_dotenv

from google.adk.agents import BaseAgent, InvocationContext, Event

from model.dto.transformer_config import TransformerConfig
from service.transformer_service import TransformerService

# Load .env for local development before any config look-ups
load_dotenv()

logger = logging.getLogger(__name__)

AGENT_INSTRUCTION = """
You are a job data enrichment agent.
Extract required technical skills and salary range from each job description in
the linkedin_output session state, then store the enriched results as
transformed_output in session state.
"""


class LinkedInJobTransformerAgent(BaseAgent):
    """Enriches raw LinkedIn job listings with LLM-extracted skills and salary.

    Accepts a :class:`TransformerConfig` (shared via the `common` package)
    which carries the Bedrock model id, AWS credentials, and LLM sampling
    parameters — identical pattern to :class:`LinkedInJobExtractorAgent`.
    """

    config_type: ClassVar[Type[TransformerConfig]] = TransformerConfig

    def __init__(
        self,
        description: str = (
            "Agent that enriches LinkedIn job listings by extracting required "
            "skills and salary range from each job description using an LLM."
        ),
        instruction: str = AGENT_INSTRUCTION,
        **kwargs,
    ):
        super().__init__(
            description=description,
            instruction=instruction,
            **kwargs,
        )

    async def _run_async_impl(
        self, ctx: InvocationContext
    ) -> AsyncGenerator[Event, None]:
        linkedin_output = ctx.session.state.get("linkedin_output")

        if not linkedin_output:
            logger.warning(
                "LinkedInJobTransformerAgent: 'linkedin_output' not found in "
                "session state — skipping."
            )
            yield Event(
                type="transform_skipped",
                data={"reason": "no linkedin_output in session state"},
            )
            return

        service = TransformerService(config=self.config)
        result = await service.transform_all(linkedin_output)

        ctx.session.state["transformed_metadata"] = result

        logger.info(
            "LinkedInJobTransformerAgent: enriched %d job(s).",
            result.get("job_count", 0),
        )
        yield Event(type="jobs_transformed", data=result)

