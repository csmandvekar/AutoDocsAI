# AutoDocs AI - Project Tasks

- [x] **Initialization & Planning** <!-- id: 0 -->
    - [x] Create project structure (monorepo) <!-- id: 1 -->
    - [x] Create `implementation_plan.md` <!-- id: 2 -->
    - [x] Define Supabase Schema (SQL) <!-- id: 3 -->
    - [x] Define Qdrant Collection Schema <!-- id: 4 -->

- [x] **Backend Development (FastAPI)** <!-- id: 5 -->
    - [x] Setup FastAPI project skeleton <!-- id: 6 -->
    - [x] Implement Supabase & Qdrant clients <!-- id: 7 -->
    - [x] Implement Google Studio LLM client <!-- id: 8 -->
    - [x] Implement Authentication (Supabase Auth Middleware) <!-- id: 9 -->
    - [x] **Ingestion Engine** <!-- id: 10 -->
        - [x] Repo cloning & normalization logic <!-- id: 11 -->
        - [x] AST Parsing & Static Analysis tools <!-- id: 12 -->
        - [x] Chunking & Embedding logic <!-- id: 13 -->
        - [ ] Worker setup (Celery/RQ + Redis) <!-- id: 14 -->
    - [x] **Agentic Core (LangGraph)** <!-- id: 15 -->
        - [x] Define Agent State & Graph <!-- id: 16 -->
        - [x] Implement PlannerAgent <!-- id: 17 -->
        - [x] Implement Specialist Agents (Docs, Test, Security, etc.) <!-- id: 18 -->
        - [x] Implement Tools (RAG, Analysis, etc.) <!-- id: 19 -->
    - [x] **API Routes** <!-- id: 20 -->
        - [x] `POST /api/repos` (Ingest) <!-- id: 21 -->
        - [x] `GET /api/repos` (List) <!-- id: 22 -->
        - [ ] `GET /api/repos/{id}` (Detail) <!-- id: 23 -->
        - [ ] `GET /api/search` (RAG) <!-- id: 24 -->

- [x] **Frontend Development (React)** <!-- id: 25 -->
    - [x] Setup React project (Vite + Tailwind) <!-- id: 26 -->
    - [x] Setup Supabase Auth Provider <!-- id: 27 -->
    - [x] Implement Dashboard (Repo List) <!-- id: 28 -->
    - [x] Implement Repo Detail View (Charts, Reports) <!-- id: 29 -->
    - [x] Implement Ingestion UI <!-- id: 30 -->

- [ ] **Verification & Polish** <!-- id: 31 -->
    - [ ] End-to-end testing of ingestion flow <!-- id: 32 -->
    - [ ] Verify RLS and Security constraints <!-- id: 33 -->
    - [ ] Finalize UI/UX <!-- id: 34 -->
