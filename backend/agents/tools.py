from langchain.tools import tool
from backend.core.database import qdrant, supabase
from backend.core.llm import get_embedding
from qdrant_client.http import models

@tool
def retrieve_chunks(query: str, repo_hash: str, n: int = 5) -> str:
    """
    Retrieves relevant code chunks from the vector database based on the query.
    """
    vector = get_embedding(query)
    results = qdrant.search(
        collection_name="code_embeddings",
        query_vector=vector,
        limit=n,
        query_filter=models.Filter(
            must=[
                models.FieldCondition(
                    key="repo_hash",
                    match=models.MatchValue(value=repo_hash)
                )
            ]
        )
    )
    
    output = []
    for res in results:
        payload = res.payload
        output.append(f"File: {payload['file_path']}\nChunk: {payload['chunk_id']}\nContent:\n{payload['content']}\n---")
        
    return "\n".join(output)

@tool
def get_repo_structure(repo_hash: str) -> str:
    """
    Returns the file structure of the repository.
    """
    # We can query embeddings_meta to get all file paths
    # This might be heavy for large repos, but okay for MVP.
    # Or we could have stored a structure summary in repos table.
    # Let's query embeddings_meta for unique file_paths.
    
    # Supabase-py doesn't support distinct easily on select without raw sql or using a view.
    # Let's try to fetch all file_paths (might be many).
    
    # Alternative: We stored `language_summary` in repos.
    # Let's just return a summary if available, or fetch a limit.
    
    repo = supabase.table("repos").select("id").eq("repo_hash", repo_hash).execute()
    if not repo.data:
        return "Repo not found."
        
    repo_id = repo.data[0]['id']
    
    # Fetch first 100 file paths
    res = supabase.table("embeddings_meta").select("file_path").eq("repo_id", repo_id).limit(100).execute()
    files = sorted(list(set([r['file_path'] for r in res.data])))
    
    return "\n".join(files)
