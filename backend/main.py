from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path
from dotenv import load_dotenv

env_path = Path(__file__).parent / ".env"
load_dotenv(dotenv_path=env_path)

app = FastAPI(title="AutoDocs AI API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

from backend.api import repos

app.include_router(repos.router, prefix="/api")

@app.get("/")
def read_root():
    return {"message": "Welcome to AutoDocs AI API"}

@app.get("/health")
def health_check():
    return {"status": "ok"}
