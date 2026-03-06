"""Core transformation logic: calls the LLM to extract skills and salary per job."""

import json
import logging
from typing import Any, Dict, List

import litellm

from model.dto.transformer_config import TransformerConfig
from model.extraction import SalaryRange, SkillExtractionResult, TransformedJob
from prompt.templates import EXTRACTION_SYSTEM_PROMPT, build_extraction_prompt

logger = logging.getLogger(__name__)

# Subset of JobListing fields that map directly onto TransformedJob
_JOB_PASSTHROUGH_FIELDS = frozenset(
    {"position", "title", "company", "location", "description",
     "posted_date", "job_url", "job_type", "job_model"}
)


class TransformerService:
    """Transforms raw LinkedIn job listings by extracting skills and salary via an LLM.

    Responsibilities (single-responsibility):
      - Build the extraction prompt.
      - Call the Bedrock LLM asynchronously via litellm.
      - Parse the structured JSON response.
      - Assemble a list of TransformedJob instances.

    Accepts a :class:`TransformerConfig` so all LLM settings and credentials
    flow through one shared, validated config object.
    """

    def __init__(self, config: TransformerConfig) -> None:
        self._config = config

        # Build litellm extra kwargs once; only include credentials that are set
        self._llm_kwargs: Dict[str, Any] = {"aws_region_name": config.aws_region_name}
        if config.aws_access_key_id:
            self._llm_kwargs["aws_access_key_id"] = config.aws_access_key_id
        if config.aws_secret_access_key:
            self._llm_kwargs["aws_secret_access_key"] = config.aws_secret_access_key

    # ------------------------------------------------------------------
    # Public interface
    # ------------------------------------------------------------------

    async def extract_from_job(self, job: Dict[str, Any]) -> SkillExtractionResult:
        """Call the LLM to extract skills and salary from a single job dict.

        Returns an empty SkillExtractionResult on any failure so that the
        overall pipeline continues rather than aborting.
        """
        prompt = build_extraction_prompt(
            title=job.get("title", ""),
            company=job.get("company", ""),
            description=job.get("description", ""),
        )
        try:
            response = await litellm.acompletion(
                model=self._config.model,
                messages=[
                    {"role": "system", "content": EXTRACTION_SYSTEM_PROMPT},
                    {"role": "user", "content": prompt},
                ],
                temperature=self._config.temperature,
                max_tokens=self._config.max_tokens,
                **self._llm_kwargs,
            )
            raw_text: str = response.choices[0].message.content or ""
            return self._parse_response(raw_text)
        except Exception as exc:  # noqa: BLE001
            logger.warning(
                "LLM extraction failed for job '%s': %s",
                job.get("title", "unknown"),
                exc,
            )
            return SkillExtractionResult()

    async def transform_all(self, linkedin_output: Dict[str, Any]) -> Dict[str, Any]:
        """Transform every job in a ``linkedin_output`` session-state dict.

        Iterates sequentially to avoid overwhelming the Bedrock endpoint;
        can be parallelised with ``asyncio.gather`` if throughput is needed.

        Returns:
            A dict with the same shape as the extractor's output, where each
            job is augmented with ``skills`` and ``salary_range``.
        """
        raw_jobs: List[Dict[str, Any]] = linkedin_output.get("jobs", [])
        transformed: List[Dict[str, Any]] = []

        for raw_job in raw_jobs:
            extraction = await self.extract_from_job(raw_job)
            enriched = TransformedJob(
                **{k: raw_job[k] for k in _JOB_PASSTHROUGH_FIELDS if k in raw_job},
                skills=extraction.skills,
                salary_range=extraction.salary_range,
            )
            transformed.append(enriched.model_dump())
            logger.debug(
                "Transformed '%s' @ %s — %d skill(s) extracted",
                raw_job.get("title"),
                raw_job.get("company"),
                len(extraction.skills),
            )

        return {
            "status": "success",
            "job_count": len(transformed),
            "jobs": transformed,
            "search_criteria": linkedin_output.get("search_criteria", {}),
        }

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    def _parse_response(self, raw_text: str) -> SkillExtractionResult:
        """Parse the LLM JSON output into a :class:`SkillExtractionResult`.

        Strips optional markdown fences that some model versions emit despite
        the prompt asking for plain JSON.
        """
        text = raw_text.strip()
        # Strip ```json ... ``` fences defensively
        if text.startswith("```"):
            lines = text.splitlines()
            text = "\n".join(
                line for line in lines if not line.strip().startswith("```")
            ).strip()

        try:
            data: Dict[str, Any] = json.loads(text)
            salary_data: Dict[str, Any] = data.get("salary_range") or {}
            salary = SalaryRange(
                min=salary_data.get("min"),
                max=salary_data.get("max"),
                currency=salary_data.get("currency", "USD"),
                period=salary_data.get("period", "year"),
            )
            skills = [s for s in data.get("skills", []) if isinstance(s, str)]
            return SkillExtractionResult(
                skills=skills,
                salary_range=salary,
                raw_response=raw_text,
            )
        except (json.JSONDecodeError, TypeError) as exc:
            logger.warning(
                "Failed to parse LLM response: %s | raw: %.300s", exc, raw_text
            )
            return SkillExtractionResult(raw_response=raw_text)
