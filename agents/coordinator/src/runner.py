import asyncio
from dotenv import load_dotenv
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

from agent import coordinator
from utility.logprovider import get_logger

load_dotenv()
_logger = get_logger()

APP_NAME = "carevo-job-agent"
USER_ID = "default_user"
SESSION_ID = "default_session"

async def setup_session_and_runner():
    session_service = InMemorySessionService()
    
    # Create the session that the SequentialAgent components will share
    session = await session_service.create_session(
        app_name=APP_NAME, 
        user_id=USER_ID, 
        session_id=SESSION_ID
    )
    
    runner = Runner(
        agent=coordinator,
        app_name=APP_NAME,
        session_service=session_service
    )
    return session, runner

async def main():
    session, runner = await setup_session_and_runner()
    
    _logger.info(">>> Starting LinkedIn Job Extraction & Transformation Pipeline")
    
    query = "Search for remote senior software engineer jobs"
    _logger.info(f"Query: {query}")
    content = types.Content(role='user', parts=[types.Part(text=query)])
    
    # Execute the SequentialAgent pipeline
    events = runner.run_async(
        user_id=USER_ID, 
        session_id=SESSION_ID, 
        new_message=content
    )
    
    async for event in events:
        if event.is_final_response() and event.content and event.content.parts:
            final_response = event.content.parts[0].text
            _logger.info("\n<<< Agent Final Response:")
            _logger.info(final_response)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except Exception as e:
        _logger.error(f"An error occurred: {e}")