import uuid
from datetime import datetime
from typing import List
from backend.ingestion.git_utils import clone_repo, cleanup_repo, normalize_github_url, compute_repo_hash
from backend.ingestion.parser import parse_repo, CodeChunk
from backend.core.database import supabase, qdrant
from backend.core.llm import get_embedding
from qdrant_client.http import models

def ingest_repo(repo_url: str, user_id: str):
    normalized_url = normalize_github_url(repo_url)
    repo_hash = compute_repo_hash(normalized_url)
    
    # Check if repo exists
    existing = supabase.table("repos").select("*").eq("repo_hash", repo_hash).execute()
    
    repo_id = None
    if existing.data:
        repo_id = existing.data[0]['id']
        # Link user if not linked
        # (This logic might be better in the API route, but good to have here too)
    else:
        # Create repo entry
        res = supabase.table("repos").insert({
            "repo_url": normalized_url,
            "repo_hash": repo_hash,
            "last_scanned_at": datetime.utcnow().isoformat()
        }).execute()
        repo_id = res.data[0]['id']
        
    # Link user_repos
    try:
        supabase.table("user_repos").insert({
            "user_id": user_id,
            "repo_id": repo_id,
            "active": True
        }).execute()
    except:
        # Ignore if already linked
        pass
        
    # Clone
    print(f"Cloning {normalized_url}...")
    repo_path = clone_repo(repo_url)
    
    try:
        # Parse
        print("Parsing...")
        chunks = parse_repo(repo_path)
        print(f"Found {len(chunks)} chunks.")
        
        # Embed & Store
        points = []
        embeddings_meta = []
        
        for chunk in chunks:
            print(f"Embedding {chunk.chunk_id}...")
            # Generate embedding
            vector = get_embedding(chunk.content)
            
            # Qdrant Point
            point_id = str(uuid.uuid4())
            points.append(models.PointStruct(
                id=point_id,
                vector=vector,
                payload={
                    "repo_hash": repo_hash,
                    "file_path": chunk.file_path,
                    "chunk_id": chunk.chunk_id,
                    "content": chunk.content,
                    "metadata": chunk.metadata
                }
            ))
            
            # Supabase Meta
            embeddings_meta.append({
                "repo_id": repo_id,
                "file_path": chunk.file_path,
                "chunk_id": chunk.chunk_id,
                "metadata": chunk.metadata
            })
            
            # Batch upload every 50
            if len(points) >= 50:
                qdrant.upsert(
                    collection_name="code_embeddings",
                    points=points
                )
                supabase.table("embeddings_meta").insert(embeddings_meta).execute()
                points = []
                embeddings_meta = []
                
        # Final batch
        if points:
            qdrant.upsert(
                collection_name="code_embeddings",
                points=points
            )
            supabase.table("embeddings_meta").insert(embeddings_meta).execute()
            
        print("Ingestion complete.")
        
    finally:
        cleanup_repo(repo_path)

def delete_repo_vectors(repo_hash: str):
    """
    Deletes all vectors associated with a repo hash from Qdrant.
    """
    qdrant.delete(
        collection_name="code_embeddings",
        points_selector=models.FilterSelector(
            filter=models.Filter(
                must=[
                    models.FieldCondition(
                        key="repo_hash",
                        match=models.MatchValue(value=repo_hash)
                    )
                ]
            )
        )
    )
