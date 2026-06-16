import os
import sys
from google.adk import Agent
from google.adk.models import Gemini
from google.adk.tools import McpToolset
from dotenv import load_dotenv

load_dotenv()

# Initialize the model
# Using gemini-2.5-flash as requested
model = Gemini(model_name="gemini-2.5-flash")

# System instruction for the agent
SYSTEM_INSTRUCTION = """
You are a GitHub profile analyst and dev card generator. When a user gives you a GitHub username, you ALWAYS follow this exact sequence: 
1. Call scrape_github
2. Call analyze_profile with the result
3. Call generate_card_html with all three inputs (username, github_data, and analysis)
4. Call save_card

Never skip steps. Be enthusiastic about developers' work. If the profile is private or doesn't exist, say so clearly.
"""

from google.adk.tools.mcp_tool.mcp_toolset import StdioConnectionParams, StdioServerParameters

# Toolset using MCP stdio transport
# Using sys.executable to ensure we use the same venv
toolset = McpToolset(
    connection_params=StdioConnectionParams(
        server_params=StdioServerParameters(
            command=sys.executable,
            args=["mcp_server.py"]
        ),
        timeout=60.0
    )
)

# Create the agent
github_card_agent = Agent(
    name="github_card_agent",
    model=model,
    instruction=SYSTEM_INSTRUCTION,
    tools=[toolset]
)

# Optional: Wrapper class if needed by main.py
class DevCardAgent:
    def __init__(self):
        self.agent = github_card_agent

    async def generate_card_data(self, username: str) -> dict:
        """Run the agent loop for the given username."""
        # This will trigger the tool sequence defined in the system instruction
        response = await self.agent.run(f"Generate a dev card for user: {username}")
        # ADK Agent.run usually returns a response object with a 'text' or similar attribute
        return {"response": response.text if hasattr(response, 'text') else str(response)}
