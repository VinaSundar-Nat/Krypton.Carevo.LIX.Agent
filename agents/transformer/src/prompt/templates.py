"""Prompt templates for extracting skills and salary from job descriptions."""


EXTRACTION_SYSTEM_PROMPT = (
    "You are a precise job data extraction assistant. "
    "Extract structured information from job descriptions accurately and concisely. "
    "Always respond with valid JSON only — no markdown fences, no explanation."
)


def build_extraction_prompt(title: str, company: str, description: str) -> str:
    """Build a user-turn prompt asking the LLM to extract skills and salary.

    The LLM is expected to reply with a single JSON object that matches the
    schema below.  Keeping the prompt explicit reduces hallucinations and
    ensures consistent JSON shape across different Bedrock model versions.

    Args:
        title: Job title from the listing.
        company: Company name from the listing.
        description: Full job description text.

    Returns:
        A formatted prompt string ready to send as a user message.
    """
    return f"""Analyse the following job posting and extract the information requested below.

Job Title: {title}
Company: {company}

Job Description:
{description}

---

Extract and return a JSON object with **exactly** this structure:

{{
  "skills": ["skill1", "skill2", ...],
  "salary_range": {{
    "min": <number or null>,
    "max": <number or null>,
    "currency": "<ISO-4217 code, default USD>",
    "period": "<year | month | hour, default year>"
  }}
}}

Extraction rules
----------------
skills:
  - Include technical skills, frameworks, libraries, tools, platforms, cloud services,
    programming languages, infrastructure tools, and AI/ML frameworks.
  - Include methodologies and architecture patterns explicitly required (e.g.
    "Microservices", "Event-Driven Architecture", "CI/CD").
  - Use canonical names: "Kubernetes" not "k8s", "TypeScript" not "TS",
    "LangGraph" not "langgraph".
  - Extract implied skills when strong context exists (e.g. mention of
    "containerised workloads" implies "Docker").
  - Keep each skill concise (1–4 words).
  - Do NOT include generic soft skills unless the job makes them mandatory.

salary_range:
  - Populate only when a salary or compensation figure is explicitly stated.
  - Set min and max to null when no salary is mentioned.
  - Normalise hourly/monthly figures to their annual equivalent when possible;
    otherwise record the stated period verbatim.

Return ONLY the JSON object. No markdown code fences. No preamble or explanation.
"""
