import os
from supabase import create_client, Client
from qdrant_client import QdrantClient
from pathlib import Path
from dotenv import load_dotenv

env_path = Path(__file__).parent.parent / ".env"
load_dotenv(dotenv_path=env_path)

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")
QDRANT_URL = os.getenv("QDRANT_URL")
QDRANT_API_KEY = os.getenv("QDRANT_API_KEY")

SUPABASE_SERVICE_ROLE_KEY = os.getenv("SUPABASE_SERVICE_ROLE_KEY")

# Use Service Role Key if available (for backend operations), otherwise fallback to Anon Key
# Note: For client-side RLS, Anon Key is used. For backend admin tasks, Service Role is better.
# However, if we use Service Role, we bypass RLS.
# Given the error 42501, the backend needs privileges to insert.
key_to_use = SUPABASE_SERVICE_ROLE_KEY if SUPABASE_SERVICE_ROLE_KEY else SUPABASE_KEY

if not SUPABASE_URL or not key_to_use:
    raise ValueError("Supabase credentials not found in environment variables.")

supabase: Client = create_client(SUPABASE_URL, key_to_use)

qdrant = QdrantClient(url=QDRANT_URL, api_key=QDRANT_API_KEY)
