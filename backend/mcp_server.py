from mcp.server.fastmcp import FastMCP
import httpx
import os
import json
import google.generativeai as genai
from typing import Dict, List, Any
from collections import Counter
from dotenv import load_dotenv

load_dotenv()

mcp = FastMCP("GitHubDevCardServer")

# Initialize Gemini API
GENAI_API_KEY = os.getenv("GOOGLE_API_KEY")
genai.configure(api_key=GENAI_API_KEY)
# Using gemini-2.5-flash as requested
model = genai.GenerativeModel("gemini-2.5-flash")

GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")

@mcp.tool()
async def scrape_github(username: str) -> dict:
    """Fetch user profile and stats from GitHub."""
    headers = {}
    if GITHUB_TOKEN:
        headers["Authorization"] = f"token {GITHUB_TOKEN}"

    async with httpx.AsyncClient(headers=headers) as client:
        # Fetch user profile
        user_res = await client.get(f"https://api.github.com/users/{username}")
        if user_res.status_code != 200:
            return {"error": f"User {username} not found: {user_res.text}"}
        user_data = user_res.json()

        # Fetch repos
        repos_res = await client.get(f"https://api.github.com/users/{username}/repos?sort=updated&per_page=30")
        repos_data = repos_res.json() if repos_res.status_code == 200 else []

        # Process top 6 repos (by stars)
        sorted_repos = sorted(repos_data, key=lambda x: x.get("stargazers_count", 0), reverse=True)
        top_6_repos = []
        languages = []
        for r in sorted_repos[:6]:
            top_6_repos.append({
                "name": r.get("name"),
                "stars": r.get("stargazers_count"),
                "language": r.get("language"),
                "description": r.get("description")
            })
            if r.get("language"):
                languages.append(r.get("language"))

        return {
            "name": user_data.get("name"),
            "avatar_url": user_data.get("avatar_url"),
            "bio": user_data.get("bio"),
            "location": user_data.get("location"),
            "public_repos": user_data.get("public_repos"),
            "followers": user_data.get("followers"),
            "top_6_repos": top_6_repos,
            "most_used_languages": dict(Counter(languages).most_common(5))
        }

@mcp.tool()
async def analyze_profile(github_data: dict) -> dict:
    """Calls Gemini with the github_data to analyze developer profile."""
    prompt = f"""
    Analyze the following GitHub profile data and return a JSON object with:
    - developer_vibe: A 1-sentence personality description.
    - top_skills: A list of 3 key skills based on their repos and languages.
    - fun_fact: A clever observation or fun fact inferred from their repositories.
    - card_theme: One of: "hacker", "builder", "researcher", "designer", "open-source-hero".

    GitHub Data:
    {json.dumps(github_data, indent=2)}

    Return ONLY the JSON object.
    """
    
    response = model.generate_content(prompt)
    try:
        content = response.text.strip()
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0].strip()
        elif "```" in content:
             content = content.split("```")[1].split("```")[0].strip()
        return json.loads(content)
    except Exception as e:
        return {
            "developer_vibe": "A dedicated coder exploring the digital realm.",
            "top_skills": ["Python", "JavaScript", "Git"],
            "fun_fact": "This developer has a penchant for clean code.",
            "card_theme": "builder",
            "error": str(e),
            "raw_response": response.text if hasattr(response, 'text') else str(response)
        }

@mcp.tool()
async def generate_card_html(username: str, github_data: dict, analysis: dict) -> str:
    """Generates a self-contained HTML string for a beautiful dev card."""
    theme = analysis.get("card_theme", "builder")
    
    themes = {
        "hacker": {"bg": "#0a0a0a", "text": "#00ff41", "accent": "#00ff41", "border": "#00ff41"},
        "builder": {"bg": "#ffffff", "text": "#333333", "accent": "#007bff", "border": "#dddddd"},
        "researcher": {"bg": "#f0f4f8", "text": "#2d3748", "accent": "#4a5568", "border": "#cbd5e0"},
        "designer": {"bg": "#fff5f5", "text": "#702459", "accent": "#d53f8c", "border": "#feb2b2"},
        "open-source-hero": {"bg": "#f6f8fa", "text": "#24292e", "accent": "#28a745", "border": "#e1e4e8"}
    }
    
    t = themes.get(theme, themes["builder"])
    
    skills_html = "".join([f'<span class="badge">{s}</span>' for s in analysis.get("top_skills", [])])
    repos_html = "".join([
        f'<div class="repo"><strong>{r["name"]}</strong> ({r["stars"]}⭐) - {r["language"] or "N/A"}<br><small>{r["description"] or ""}</small></div>'
        for r in github_data.get("top_6_repos", [])[:3]
    ])

    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            .card {{
                background: {t['bg']};
                color: {t['text']};
                border: 2px solid {t['border']};
                border-radius: 12px;
                padding: 24px;
                width: 400px;
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                box-shadow: 0 4px 15px rgba(0,0,0,0.1);
            }}
            .header {{ display: flex; align-items: center; margin-bottom: 20px; }}
            .avatar {{ width: 80px; height: 80px; border-radius: 50%; margin-right: 20px; border: 2px solid {t['accent']}; }}
            .vibe {{ font-style: italic; margin-bottom: 15px; font-size: 0.9em; }}
            .badge {{
                background: {t['accent']};
                color: white;
                padding: 4px 8px;
                border-radius: 4px;
                font-size: 12px;
                margin-right: 5px;
            }}
            .stats {{ display: flex; justify-content: space-between; margin-top: 15px; font-size: 0.8em; border-top: 1px solid {t['border']}; padding-top: 10px; }}
            .repos {{ margin-top: 20px; }}
            .repo {{ margin-bottom: 10px; font-size: 0.85em; border-left: 3px solid {t['accent']}; padding-left: 10px; }}
            h2 {{ margin: 0; color: {t['accent']}; }}
        </style>
    </head>
    <body>
        <div class="card">
            <div class="header">
                <img src="{github_data.get('avatar_url')}" class="avatar">
                <div>
                    <h2>{github_data.get('name') or username}</h2>
                    <p>@{username}</p>
                </div>
            </div>
            <p class="vibe">"{analysis.get('developer_vibe')}"</p>
            <div class="skills">{skills_html}</div>
            <div class="stats">
                <span>📦 {github_data.get('public_repos')} Repos</span>
                <span>👥 {github_data.get('followers')} Followers</span>
            </div>
            <div class="repos">
                <strong>Top Repositories:</strong>
                {repos_html}
            </div>
            <p style="font-size: 0.7em; margin-top: 15px; opacity: 0.8;">💡 {analysis.get('fun_fact')}</p>
        </div>
    </body>
    </html>
    """
    return html

@mcp.tool()
async def save_card(username: str, html: str) -> str:
    """Saves the HTML to static/cards/{username}.html and returns the path."""
    os.makedirs("static/cards", exist_ok=True)
    file_path = f"static/cards/{username}.html"
    with open(file_path, "w") as f:
        f.write(html)
    return f"/static/cards/{username}.html"

if __name__ == "__main__":
    mcp.run()
