# 🚀 GitHub Dev Card Generator

![GitHub Dev Card Generator](https://img.shields.io/badge/Status-Active-brightgreen?style=for-the-badge) ![Python](https://img.shields.io/badge/Python-3.10+-blue?style=for-the-badge&logo=python&logoColor=white) ![FastAPI](https://img.shields.io/badge/FastAPI-005571?style=for-the-badge&logo=fastapi) ![Gemini](https://img.shields.io/badge/Gemini_AI-8E75B2?style=for-the-badge&logo=google&logoColor=white) ![Docker](https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white)

The **GitHub Dev Card Generator** is an AI-powered application that analyzes any developer's GitHub profile and generates a beautifully styled, personalized "Dev Persona Card". Powered by the **Google Gemini 2.5 Flash** model and the **Model Context Protocol (MCP)**, this tool extracts a developer's top languages, most popular repositories, and overarching coding style to produce a fun, shareable HTML card.

## ✨ Features

- **🧠 AI-Powered Persona Analysis**: Uses Google's Gemini to classify your developer "vibe" (e.g., *Hacker*, *Builder*, *Researcher*, *Designer*, *Open-Source-Hero*).
- **📊 GitHub Integration**: Securely scrapes a user's GitHub profile, extracting followers, repository stars, and language distribution.
- **🎨 Dynamic Theming**: Automatically applies visually stunning themes to the generated HTML cards based on the AI's personality assessment.
- **⚡ Fast & Asynchronous**: Built with FastAPI and `httpx` for high-performance, non-blocking requests.
- **🐳 Docker Ready**: Comes with a fully configured `docker-compose.yml` for instant, isolated deployment.

## 🏗️ Architecture

The application is structured into two main components:
- **`backend/`**: A Python-based FastAPI application that exposes the endpoints, interfaces with the Gemini AI using the official SDK, and interacts with the GitHub REST API.
- **`frontend/`**: A lightweight frontend interface providing a sleek UI for users to input a GitHub handle and immediately view their generated Dev Card.

## ⚙️ Prerequisites

- **Docker & Docker Compose** (Recommended for easy setup)
- *Alternatively, for local development:* Python 3.10+
- A Google Gemini API Key
- A GitHub Personal Access Token (for higher rate limits)

## 🔑 Environment Variables

To run the application, you need to configure your environment variables. 
Copy the `.env.example` file to `.env` in the `backend/` directory:

```bash
cd backend
cp .env.example .env
```

Update the `backend/.env` file with your credentials:

```ini
GOOGLE_API_KEY=your_gemini_api_key_here
GITHUB_TOKEN=your_github_token_here
GOOGLE_CLOUD_PROJECT=githubcard-496507
```

> **Note**: Your `GITHUB_TOKEN` is optional but highly recommended to avoid hitting GitHub API rate limits.

## 🚀 Quickstart (Docker)

The absolute easiest way to get the project running is via Docker Compose:

1. Clone the repository:
   ```bash
   git clone https://github.com/Honoured-1-byte/gitCard.git
   cd gitCard
   ```
2. Ensure your `backend/.env` file is populated.
3. Build and run the containers:
   ```bash
   docker-compose up --build
   ```
4. Access the application:
   - **Frontend UI**: [http://localhost:80](http://localhost:80) (or whichever port is mapped)
   - **Backend API Docs**: [http://localhost:8000/docs](http://localhost:8000/docs)

## 💻 Local Development

If you prefer to run the application directly on your host machine:

### Backend Setup
```bash
cd backend
python -m venv .venv
source .venv/bin/activate  # On Windows use: .venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

### Frontend Setup
The frontend is composed of static HTML files. You can serve them using any static web server. For example:
```bash
cd frontend
python -m http.server 8080
```

## 🎮 Usage

1. Open the application in your browser.
2. Enter any valid **GitHub Username** (e.g., `torvalds`, `Honoured-1-byte`).
3. Click "Generate".
4. The system will contact the backend, pull the user's latest stats, feed them through Gemini for analysis, and render a uniquely themed, downloadable Developer Card!

## 📜 License

This project is licensed under the MIT License.
