from extract_agent import LinkedInJobExtractorAgent
from transform_agent import LinkedInJobTransformerAgent
from common.extractorconfig import ExtractorConfig
from model.dto.transformer_config import TransformerConfig
from dotenv import load_dotenv
from google.genai import types 
from google.adk.agents import SequentialAgent
from google.adk.tools import LongRunningFunctionTool
from google.adk.models.lite_llm import LiteLlm
from google.adk.a2a.utils.agent_to_a2a import to_a2a
from config import get_config, get_environment
import os

extractor_config = ExtractorConfig(
    linkedin_email=get_config('LINKEDIN_EMAIL'),
    linkedin_password=get_config('LINKEDIN_PASSWORD'),
    browserbase_api_key=get_config('BROWSERBASE_API_KEY'), 
    browserbase_project_id=get_config('BROWSERBASE_PROJECT_ID'),
    default_job_title=get_config('DEFAULT_JOB_TITLE', 'senior software engineer'),
    default_job_type=get_config('DEFAULT_JOB_TYPE', 'Full-time'),
    default_workplace_type=get_config('DEFAULT_WORKPLACE_TYPE', 'Remote'),
    default_max_jobs=get_config('DEFAULT_MAX_JOBS', 10)
) 

transformer_config = TransformerConfig(
    model=get_config('TRANSFORMER_LLM_MODEL', 'bedrock/anthropic.claude-3-5-haiku-20241022-v1:0'),
    aws_region_name=get_config('AWS_REGION_NAME', 'us-east-1'),
    aws_access_key_id=get_config('AWS_ACCESS_KEY_ID') if get_environment() == 'local' else None,
    aws_secret_access_key=get_config('AWS_SECRET_ACCESS_KEY') if get_environment() == 'local' else None,
    temperature=float(get_config('TRANSFORMER_LLM_TEMPERATURE', 0.1)),
    max_tokens=int(get_config('TRANSFORMER_LLM_MAX_TOKENS', 1024)),
)

llm_config = {
    'model': get_config('LLM_MODEL', 'bedrock/anthropic.claude-3-5-sonnet-20241022-v2:0'),
    'aws_region_name': get_config('AWS_REGION_NAME', 'us-east-1'),
    'aws_access_key_id': get_config('AWS_ACCESS_KEY_ID') if get_environment() == 'local' else None,
    'aws_secret_access_key': get_config('AWS_SECRET_ACCESS_KEY') if get_environment() == 'local' else None,
}

GENERATION_CONFIG=types.GenerateContentConfig(
        # Low temperature 0.0 -0.3 means the model will be more focused and deterministic in its responses, which is ideal for information extraction tasks.
        # Mid Temperature 0.4 - 0.6 allows for some creativity and variation in responses, which can be useful for generating more natural language outputs while still maintaining relevance to the input.
        # High temperature 0.7 - 1.2 + can lead to more diverse and creative responses, but may also result in less focused and more random outputs, which might not be ideal for tasks that require precision and accuracy.
        # For the LinkedIn job extraction agent, a lower temperature (e.g., 0.2) is recommended to ensure that the model provides more focused and accurate information based on the input criteria.        
        temperature=0.2, 
        max_output_tokens=250,
        safety_settings=[
            types.SafetySetting(
                category=types.HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT,
                threshold=types.HarmBlockThreshold.BLOCK_LOW_AND_ABOVE,
            )
        ]
    )

extractor_agent = LinkedInJobExtractorAgent(config=extractor_config)
transformer_agent = LinkedInJobTransformerAgent(config=transformer_config)

coordinator = SequentialAgent(
    name="Coordinator",
    model=LiteLlm(
        model=get_config('LLM_MODEL', 'bedrock/anthropic.claude-3-5-sonnet-20241022-v2:0'),
        aws_region_name=get_config('AWS_REGION_NAME', 'us-east-1'),
        aws_access_key_id=get_config('AWS_ACCESS_KEY_ID') if get_environment() == 'local' else None,
        aws_secret_access_key=get_config('AWS_SECRET_ACCESS_KEY') if get_environment() == 'local' else None,
    ),
    instruction=(
        "You are a LinkedIn job intelligence coordinator. "
        "Run the pipeline in order: "
        "1. ExtractorAgent — search LinkedIn and collect raw job listings. "
        "2. TransformerAgent — enrich each listing with extracted skills and salary range. "
        "Delegate all work to the sub-agents; do not perform extraction or transformation yourself."
    ),
    description="Coordinates LinkedIn job extraction and transformation pipeline.",
    sub_agents=[extractor_agent, transformer_agent]
)


# Load A2A agent card from a file
agent_card_path = os.path.join(os.path.dirname(__file__), "agent-card.json")
a2a_app = to_a2a(coordinator, port=8001, agent_card=agent_card_path)

