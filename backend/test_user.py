import asyncio
import os
from mcp_server import scrape_github, analyze_profile, generate_card_html, save_card

async def test_user(username):
    print(f"--- Testing end-to-end for {username} ---")
    github_data = await scrape_github(username)
    if "error" in github_data:
        print(f"FAILED: scrape_github - {github_data['error']}")
        return

    analysis = await analyze_profile(github_data)
    html_card = await generate_card_html(username, github_data, analysis)
    path = await save_card(username, html_card)
    print(f"Saved to: {path}")

if __name__ == "__main__":
    asyncio.run(test_user("Honoured-1-byte"))
