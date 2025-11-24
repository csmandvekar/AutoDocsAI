# AutoDocs AI - Walkthrough

## Overview
AutoDocs AI is a multi-agent documentation and analysis system. It allows users to ingest GitHub repositories, which are then analyzed by AI agents to produce architectural insights, documentation, and security reports.

## Architecture
- **Backend**: FastAPI (Python)
- **Frontend**: React (Vite + Tailwind)
- **Database**: Supabase (PostgreSQL)
- **Vector DB**: Qdrant
- **LLM**: Google Gemini (via LangChain/LangGraph)
- **Orchestration**: LangGraph

## Setup Instructions

### Prerequisites
- Python 3.10+
- Node.js 18+
- Supabase Project
- Qdrant Instance
- Google AI Studio API Key

### Backend Setup
1. Navigate to `backend/`.
2. Create a virtual environment: `python -m venv venv`.
3. Activate it: `.\venv\Scripts\Activate`.
4. Install dependencies: `pip install -r requirements.txt`.
5. Create `.env` from `.env.example` and fill in credentials.
6. Initialize Qdrant collection: `python backend/init_qdrant.py`.
7. Run the server: `uvicorn backend.main:app --reload`.

### Frontend Setup
1. Navigate to `frontend/`.
2. Install dependencies: `npm install`.
3. Create `.env` from `.env.example` and fill in credentials.
4. Run the dev server: `npm run dev`.

## Features Implemented
### Repository Ingestion
- **Cloning**: Shallow clones repositories to ephemeral storage.
- **Parsing**: Custom AST parsing for Python (and text-based for others).
- **Chunking**: Logical chunking by functions/classes.
- **Embedding**: Google Gemini embeddings stored in Qdrant.

### Agentic Analysis
- **LangGraph**: Orchestrates the analysis workflow.
- **PlannerAgent**: Determines the analysis plan.
- **DocsAgent**: Analyzes documentation quality.
- **SecurityAgent**: Checks for security issues.
- **Tools**: RAG retrieval and metadata lookup.

### Dashboard
- **Authentication**: Supabase Auth (GitHub/Google).
- **Repo Management**: Add, List, Delete repositories.
- **Quota**: Enforces 5 repos per user.
- **Detail View**: Triggers and displays analysis reports.

## Next Steps
- Implement more sophisticated chunking for JS/TS.
- Add more specialized agents (Test, Optimization).
- Generate visual architecture diagrams.
- Deploy to cloud (Docker/K8s).
