from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from pydantic import BaseModel
from typing import List, Optional
from backend.core.auth import get_current_user
from backend.core.database import supabase
from backend.ingestion.manager import ingest_repo

router = APIRouter(prefix="/repos", tags=["repos"])

class RepoCreate(BaseModel):
    url: str

class RepoResponse(BaseModel):
    id: str
    repo_url: str
    repo_hash: str
    active: bool

@router.post("/", response_model=RepoResponse)
def create_repo(
    repo: RepoCreate, 
    background_tasks: BackgroundTasks,
    user=Depends(get_current_user)
):
    # Check quota
    user_repos = supabase.table("user_repos").select("*").eq("user_id", user.id).eq("active", True).execute()
    if len(user_repos.data) >= 5:
        raise HTTPException(status_code=400, detail="Quota exceeded. Max 5 repos.")

    # Trigger ingestion
    # We need to return the repo ID, but ingestion might take time.
    # So we start ingestion in background.
    
    # For now, we'll just trigger it. The manager handles DB insertion.
    # But we need to return something.
    # Let's do a quick check or pre-insert in manager?
    # The manager inserts. 
    # Let's refactor manager to return the repo_id immediately if possible, or just run it here.
    
    # Actually, let's just run the ingestion in background.
    # But the user wants to see the repo immediately in the list with "Ingesting" status?
    # The prompt says: "If not exists: create new repos entry... and enqueue ingestion job."
    
    # So I should insert into DB here first.
    from backend.ingestion.git_utils import normalize_github_url, compute_repo_hash
    
    normalized = normalize_github_url(repo.url)
    repo_hash = compute_repo_hash(normalized)
    
    # Check if exists
    existing = supabase.table("repos").select("*").eq("repo_hash", repo_hash).execute()
    repo_id = None
    
    if existing.data:
        repo_id = existing.data[0]['id']
    else:
        res = supabase.table("repos").insert({
            "repo_url": normalized,
            "repo_hash": repo_hash,
            "last_scanned_at": None
        }).execute()
        repo_id = res.data[0]['id']
        
    # Link user
    try:
        supabase.table("user_repos").insert({
            "user_id": user.id,
            "repo_id": repo_id,
            "active": True
        }).execute()
    except:
        pass # Already linked
        
    background_tasks.add_task(ingest_repo, repo.url, user.id)
    
    return {
        "id": repo_id,
        "repo_url": normalized,
        "repo_hash": repo_hash,
        "active": True
    }

@router.get("/", response_model=List[RepoResponse])
def list_repos(user=Depends(get_current_user)):
    # Get user repos
    # Join repos table
    # Supabase-py doesn't support joins easily in one query unless using views or raw sql.
    # But we can select from user_repos and then fetch repos.
    
    user_repos = supabase.table("user_repos").select("repo_id, active").eq("user_id", user.id).eq("active", True).execute()
    repo_ids = [r['repo_id'] for r in user_repos.data]
    
    if not repo_ids:
        return []
        
    repos = supabase.table("repos").select("*").in_("id", repo_ids).execute()
    
    # Merge active status
    result = []
    for r in repos.data:
        result.append({
            "id": r['id'],
            "repo_url": r['repo_url'],
            "repo_hash": r['repo_hash'],
            "active": True
        })
        
    return result

@router.delete("/{repo_id}")
def delete_repo(repo_id: str, user=Depends(get_current_user)):
    # 1. Deactivate for this user
    supabase.table("user_repos").delete().eq("user_id", user.id).eq("repo_id", repo_id).execute()
    
    # 2. Check if any other users are using this repo
    remaining_links = supabase.table("user_repos").select("user_id").eq("repo_id", repo_id).execute()
    
    if not remaining_links.data:
        # No one else is using it. Full cleanup.
        print(f"Repo {repo_id} is orphaned. Performing full cleanup.")
        
        # Get repo hash first
        repo_res = supabase.table("repos").select("repo_hash").eq("id", repo_id).execute()
        if repo_res.data:
            repo_hash = repo_res.data[0]['repo_hash']
            
            # Delete from Qdrant
            from backend.ingestion.manager import delete_repo_vectors
            try:
                delete_repo_vectors(repo_hash)
            except Exception as e:
                print(f"Error deleting vectors: {e}")
            
            # Delete from Postgres (Cascading usually handles this if set up, but let's be explicit or rely on cascade)
            # Assuming no cascade on delete for safety in schema, we delete manually.
            # Actually, schema might not have cascade.
            supabase.table("embeddings_meta").delete().eq("repo_id", repo_id).execute()
            supabase.table("analyses").delete().eq("repo_id", repo_id).execute()
            supabase.table("repos").delete().eq("id", repo_id).execute()
            
        return {"status": "deleted_fully"}
        
    return {"status": "unlinked"}

@router.post("/{repo_id}/analyze")
async def analyze_repo(repo_id: str, force: bool = False, user=Depends(get_current_user)):
    # Fetch repo
    repo = supabase.table("repos").select("*").eq("id", repo_id).execute()
    if not repo.data:
        raise HTTPException(status_code=404, detail="Repo not found")
        
    repo_data = repo.data[0]
    repo_hash = repo_data['repo_hash']
    latest_analysis_id = repo_data.get('latest_analysis_id')
    
    # Check cache
    if latest_analysis_id and not force:
        print("Returning cached analysis.")
        analysis = supabase.table("analyses").select("*").eq("id", latest_analysis_id).execute()
        if analysis.data:
            # We need to fetch the report content. For now it's in the DB? 
            # Wait, previous code inserted "report.md" as path but didn't save content?
            # Ah, the previous code just returned `result['final_report']` directly.
            # We need to store the actual report text in DB to cache it properly.
            # Let's assume we add a 'content' column or just store it in 'score_summary' for now?
            # Or better, let's just re-run if we can't find the content.
            # But wait, the user wants caching.
            # Let's check if we can store the report in the `analyses` table.
            # Schema has `score_summary` (jsonb) and `report_path` (text).
            # I'll store the report text in `score_summary` for now as a hack, or just add a column?
            # Adding a column requires migration.
            # I'll store it in `score_summary` -> `{"total": 80, "report_text": "..."}`
            
            cached_score = analysis.data[0]['score_summary']
            if cached_score and 'report_text' in cached_score:
                return {"status": "complete", "report": cached_score['report_text'], "cached": True}
    
    # Run Agent Graph
    from backend.agents.planner import app as agent_app
    
    initial_state = {
        "repo_id": repo_id,
        "repo_hash": repo_hash,
        "user_query": None,
        "plan": [],
        "results": {},
        "final_report": None,
        "messages": []
    }
    
    # Run synchronously
    result = agent_app.invoke(initial_state)
    final_report = result.get('final_report', "No report generated.")
    
    # Save analysis
    analysis_res = supabase.table("analyses").insert({
        "repo_id": repo_id,
        "score_summary": {"total": 80, "report_text": final_report}, 
        "report_path": "report.md", 
    }).execute()
    
    # Update repo latest_analysis_id
    analysis_id = analysis_res.data[0]['id']
    supabase.table("repos").update({"latest_analysis_id": analysis_id}).eq("id", repo_id).execute()
    
    return {"status": "complete", "report": final_report, "cached": False}
