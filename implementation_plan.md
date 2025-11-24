# AutoDocs AI - Implementation Plan

## Goal Description
Build a production-grade multi-agent automatic documentation, architecture analysis, and code intelligence product. The system will allow users to ingest GitHub repositories, perform deep analysis using multiple AI agents, and view comprehensive reports and metrics.

## User Review Required
> [!IMPORTANT]
> **External Dependencies**: This project requires active Supabase and Qdrant instances.
> **API Keys**: Google Studio LLM API key is required.
> **Quota**: Max 5 repos per user.

## Proposed Changes

### Project Structure
The project will be a monorepo with the following structure:
- `backend/`: FastAPI application
- `frontend/`: React application
- `worker/`: Ingestion worker (RQ/Celery)
- `docker-compose.yml`: For local development (Redis, Qdrant)

### Database Schema (Supabase)
#### Tables
- **`repos`**: Stores repository metadata.
    - `id` (UUID, PK)
    - `repo_url` (Text)
    - `repo_hash` (Text, Unique)
    - `clone_path` (Text)
    - `language_summary` (JSONB)
    - `last_scanned_at` (Timestamp)
    - `latest_analysis_id` (UUID, FK)
- **`user_repos`**: Links users to repos with active status.
    - `user_id` (UUID, FK to auth.users)
    - `repo_id` (UUID, FK to repos)
    - `active` (Boolean)
    - Primary Key: (user_id, repo_id)
- **`analyses`**: Stores analysis results.
    - `id` (UUID, PK)
    - `repo_id` (UUID, FK)
    - `score_summary` (JSONB)
    - `report_path` (Text)
    - `created_at` (Timestamp)
- **`embeddings_meta`**: Mirrors Qdrant metadata.
    - `id` (UUID, PK)
    - `repo_id` (UUID, FK)
    - `file_path` (Text)
    - `chunk_id` (Text)
    - `metadata` (JSONB)

### Vector Database (Qdrant)
- **Collection**: `code_embeddings`
- **Payload**: `repo_hash`, `file_path`, `chunk_id`, `language`, `code_snippet`

### Backend (FastAPI)
#### Dependencies
- `fastapi`, `uvicorn`, `supabase`, `qdrant-client`, `google-generativeai`, `langgraph`, `langchain`, `redis`, `rq`
- `radon`, `bandit`, `pylint` (for analysis)

#### API Routes
- `POST /api/repos`: Ingest repo (Async job trigger)
- `GET /api/repos`: List active repos
- `GET /api/repos/{id}`: Repo details
- `DELETE /api/repos/{id}`: Deactivate repo
- `GET /api/analyses/{id}/report`: Get report
- `GET /api/search`: RAG search

### Ingestion Worker
1.  **Clone**: Shallow clone (`git clone --depth 1`)
2.  **Pre-process**: Remove binary/lock files.
3.  **Analysis**:
    -   AST parsing (Python `ast`, JS `acorn` via subprocess or specialized libs)
    -   Static Analysis (`radon`, `bandit`)
4.  **Chunking**: Logical chunking (Function/Class based).
5.  **Embedding**: Google Gemini Embeddings.
6.  **Storage**: Qdrant (Vectors) + Supabase (Metadata).

### Agentic Core (LangGraph)
- **State**: `RepoState` (metadata, analysis_results, plan, findings)
- **Agents**:
    -   `PlannerAgent`: Decomposes analysis tasks.
    -   `StructureAgent`: Analyzes file/folder structure.
    -   `DocsAgent`: Reviews README/Docstrings.
    -   `SecurityAgent`: Checks for vulnerabilities.
    -   `TestAgent`: Analyzes test coverage.
    -   `OptimizationAgent`: Suggests improvements.
-   **Workflow**: Planner -> [Parallel Agents] -> Aggregator -> Report Generator.

### Frontend (React)
- **Tech**: Vite, React, Tailwind CSS, Recharts (for radar charts), React Query.
- **Pages**:
    -   `Login`: Supabase Auth widget.
    -   `Dashboard`: List of repos, "Add Repo" button.
    -   `RepoDetail`: Tabs for Overview, Architecture, Security, Docs.
    -   `ReportView`: Render HTML report.

## Verification Plan
### Automated Tests
- Unit tests for chunking logic.
- Integration tests for API routes (mocking Supabase/Qdrant).
- End-to-end test: Ingest a sample public repo and verify report generation.

### Manual Verification
- Deploy to local Docker environment.
- Log in via Supabase.
- Add a repo (e.g., `fastapi/fastapi`).
- Verify dashboard updates and report is generated.
- Check Qdrant for embeddings.
