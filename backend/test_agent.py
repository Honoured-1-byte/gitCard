import asyncio
import os
from agent import github_card_agent
from google.genai.types import Content, Part
from dotenv import load_dotenv

load_dotenv()

async def test_agent():
    username = "torvalds"
    print(f"--- Testing Agent for {username} ---")
    
    # Run the agent directly
    # Note: Agent.run might be sync or async depending on ADK version
    # Looking at agent.py, it's used in DevCardAgent as await self.agent.run
    
    response = await github_card_agent.run(f"Generate a dev card for user: {username}")
    print("Agent Response:")
    print(response.text if hasattr(response, 'text') else str(response))

if __name__ == "__main__":
    asyncio.run(test_agent())
