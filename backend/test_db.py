import os
from pathlib import Path
from dotenv import load_dotenv
from supabase import create_client

# Load env
env_path = Path(__file__).parent / ".env"
load_dotenv(dotenv_path=env_path)

url = os.getenv("SUPABASE_URL")
key = os.getenv("SUPABASE_KEY")

if not url or not key:
    print("Error: Missing credentials")
    exit(1)

supabase = create_client(url, key)

try:
    print("Testing connection to 'repos' table...")
    res = supabase.table("repos").select("count", count="exact").execute()
    print(f"Repos table accessible. Count: {res.count}")
    
    print("\nTesting connection to 'user_repos' table...")
    res = supabase.table("user_repos").select("count", count="exact").execute()
    print(f"User_repos table accessible. Count: {res.count}")
    
except Exception as e:
    print(f"\nERROR: {e}")
