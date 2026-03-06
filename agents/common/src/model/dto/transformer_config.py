"""Configuration model for the LinkedIn Job Transformer Agent.

Lives in the shared `common` package so it can be consumed by both the
transformer agent and the coordinator without duplication.
"""

from typing import Optional

from google.adk.agents import BaseAgentConfig


class TransformerConfig(BaseAgentConfig):
    """Configuration for the LinkedIn Job Transformer Agent.

    Inherits from BaseAgentConfig following the same pattern as ExtractorConfig,
    so it can be passed directly into a BaseAgent subclass.
    """

    # Bedrock model — Claude 3.5 Haiku is the best choice for fast, cost-efficient
    # structured JSON extraction tasks.
    model: str = "bedrock/anthropic.claude-3-5-haiku-20241022-v1:0"
    aws_region_name: str = "us-east-1"

    # Credentials — only needed locally; IAM role handles auth in dev/prod.
    aws_access_key_id: Optional[str] = None
    aws_secret_access_key: Optional[str] = None

    # LLM sampling — keep temperature very low for deterministic JSON output.
    temperature: float = 0.1
    max_tokens: int = 1024
