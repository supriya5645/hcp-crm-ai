# HCP CRM AI 💊🤖

This project implements an AI-first HCP interaction logging experience for Life Sciences field reps. The app combines a locked, structured form with a conversational AI assistant powered by LangGraph and Groq-compatible LLMs, making the interaction entry flow feel natural while still enforcing the assignment constraint that the form is populated by the AI rather than manual typing.

## What is included

- A polished split-screen UI for logging interactions
- A read-only form that auto-fills from AI tool output
- A LangGraph-based CRM agent with five tools
- Persistent interaction and HCP data stored in SQLite
- A local fallback path so the demo still works even when no Groq API key is configured

## LangGraph tools

1. log_interaction - Create a new interaction and extract summary, sentiment, follow-up, and products
2. edit_interaction - Update an existing interaction via natural-language instructions
3. search_hcp_profile - Find HCPs by name, specialty, territory, or institution
4. get_interaction_history - Retrieve history and an AI trend summary
5. suggest_next_action - Recommend next best actions for an HCP

## Tech stack

- Frontend: React, Vite, Redux Toolkit
- Backend: FastAPI, SQLAlchemy (async), LangGraph, LangChain
- AI: Groq model integration with gemma2-9b-it and optional llama-3.3-70b-versatile usage
- Database: SQLite for easy local demo setup

## Run locally

### Backend

1. Open a terminal in the backend folder
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Start the server:
   ```bash
   python -m uvicorn app.main:app --reload
   ```
4. The API will be available at http://localhost:8000

### Frontend

1. Open a second terminal in the frontend folder
2. Install dependencies:
   ```bash
   npm install
   ```
3. Start the UI:
   ```bash
   npm run dev
   ```
4. Open http://localhost:5173

## Demo prompts

Try these in the chat panel:

- "Today I met with Dr. Sarah Mitchell and discussed treatment options. The sentiment was positive and I shared a brochure."
- "Edit the interaction and change the sentiment to neutral."
- "Search for Dr. Patel"
- "Suggest next actions for Dr. Emily Chen"

## Submission notes

This implementation is structured so the demo can be shown quickly in a 10–15 minute walkthrough: UI, AI tool behavior, and the core backend code path are all in place.
