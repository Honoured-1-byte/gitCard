import asyncio
import os
import json
from mcp_server import scrape_github, analyze_profile, generate_card_html, save_card

async def test_end_to_end():
    username = "torvalds"
    print(f"--- Testing end-to-end for {username} ---")

    # 1. Scrape GitHub
    print("1. Calling scrape_github...")
    github_data = await scrape_github(username)
    if "error" in github_data:
        print(f"FAILED: scrape_github - {github_data['error']}")
        return

    # 2. Analyze Profile
    print("2. Calling analyze_profile...")
    analysis = await analyze_profile(github_data)
    if "error" in analysis:
        print(f"WARNING: analyze_profile had an error, using fallback - {analysis['error']}")

    # 3. Generate HTML Card
    print("3. Calling generate_card_html...")
    html_card = await generate_card_html(username, github_data, analysis)
    
    # 4. Save Card
    print("4. Calling save_card...")
    path = await save_card(username, html_card)
    print(f"Saved to: {path}")

    # Results
    print("\n--- Summary Results ---")
    print(f"Card Theme: {analysis.get('card_theme')}")
    print(f"Developer Vibe: {analysis.get('developer_vibe')}")
    print("------------------------")

if __name__ == "__main__":
    asyncio.run(test_end_to_end())
