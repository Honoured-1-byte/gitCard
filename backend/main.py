from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
import os
import uvicorn
from agent import github_card_agent
from google.adk import Runner
from google.adk.sessions import InMemorySessionService
from google.adk.memory import InMemoryMemoryService
from google.genai.types import Content, Part
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="GitHub Dev Card Generator API")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize Services
agent_engine_id = os.getenv("AGENT_ENGINE_ID")
project_id = os.getenv("GOOGLE_CLOUD_PROJECT")

if agent_engine_id:
    from google.adk.sessions import VertexAiSessionService
    from google.adk.memory import VertexAiMemoryBankService
    session_service = VertexAiSessionService(
        project=project_id,
        location="us-central1",
        agent_engine_id=agent_engine_id
    )
    memory_service = VertexAiMemoryBankService(
        project=project_id,
        location="us-central1",
        agent_engine_id=agent_engine_id
    )
else:
    # Fallback for local development or when Agent Engine is not configured
    session_service = InMemorySessionService()
    memory_service = InMemoryMemoryService()


# Create Runner
runner = Runner(
    app_name="github_card_app",
    agent=github_card_agent,
    session_service=session_service,
    memory_service=memory_service,
    auto_create_session=True
)

# Ensure static directory exists and mount it
STATIC_DIR = os.path.join(os.path.dirname(__file__), "static")
CARDS_DIR = os.path.join(STATIC_DIR, "cards")
os.makedirs(CARDS_DIR, exist_ok=True)
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

class GenerateRequest(BaseModel):
    username: str

@app.get("/", response_class=HTMLResponse)
async def root():
    index_path = os.path.join(STATIC_DIR, "index.html")
    if os.path.exists(index_path):
        with open(index_path, "r") as f:
            return f.read()
    return {"message": "GitHub Dev Card Generator API is running. index.html not found in static/"}

@app.get("/health")
async def health():
    return {"status": "healthy"}

@app.post("/generate")
async def generate_card(request: GenerateRequest):
    username = request.username
    session_id = f"session_{username}"
    user_id = "default_user"
    
    try:
        # Run the agent with the specified session
        # runner.run is a generator
        events = runner.run(
            user_id=user_id,
            session_id=session_id,
            new_message=Content(
                role="user",
                parts=[Part(text=f"Generate a dev card for user: {username}")]
            )
        )
        
        # Consume the generator to ensure the agent finishes its tasks
        final_text = ""
        for event in events:
            # Accumulate text from events if they have it
            # ADK events might have different structures depending on version
            if hasattr(event, 'text') and event.text:
                final_text += event.text
        
        # The agent is instructed to save the card to static/cards/{username}.html
        card_file_path = os.path.join(CARDS_DIR, f"{username}.html")
        card_url = f"/static/cards/{username}.html"
        
        # Wait a bit for the tool to finish writing if needed (though it should be sync)
        if not os.path.exists(card_file_path):
             # If it doesn't exist, maybe the agent failed or skipped steps
             raise HTTPException(status_code=500, detail=f"Card generation failed for {username}. Agent response: {final_text}")

        with open(card_file_path, "r") as f:
            html_content = f.read()

        return {
            "username": username,
            "card_url": card_url,
            "html": html_content,
            "agent_response": final_text
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/card/{username}")
async def get_card(username: str):
    card_file_path = os.path.join(CARDS_DIR, f"{username}.html")
    if not os.path.exists(card_file_path):
        raise HTTPException(status_code=404, detail="Card not found for this user.")
    
    with open(card_file_path, "r") as f:
        html_content = f.read()
    
    return HTMLResponse(content=html_content)

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8080)
