import hashlib
import re
import shutil
import tempfile
import os
from git import Repo

def normalize_github_url(url: str) -> str:
    """
    Normalizes a GitHub URL to 'owner/repo' format.
    """
    url = url.lower().strip()
    if url.endswith(".git"):
        url = url[:-4]
    if url.endswith("/"):
        url = url[:-1]
    
    # Extract owner/repo
    match = re.search(r"github\.com/([^/]+)/([^/]+)", url)
    if match:
        return f"{match.group(1)}/{match.group(2)}"
    
    # Fallback if it's already owner/repo or other format
    parts = url.split("/")
    if len(parts) >= 2:
        return f"{parts[-2]}/{parts[-1]}"
    
    raise ValueError(f"Invalid GitHub URL: {url}")

def compute_repo_hash(normalized_url: str) -> str:
    """
    Computes SHA256 hash of the normalized URL.
    """
    return hashlib.sha256(normalized_url.encode()).hexdigest()

def clone_repo(url: str) -> str:
    """
    Clones a repo to a temporary directory.
    Returns the path to the cloned repo.
    """
    temp_dir = tempfile.mkdtemp(prefix="autodocs_")
    try:
        Repo.clone_from(url, temp_dir, depth=1)
        return temp_dir
    except Exception as e:
        shutil.rmtree(temp_dir)
        raise e

import stat

def on_rm_error(func, path, exc_info):
    """
    Error handler for shutil.rmtree.
    If the error is due to an access error (read only file)
    it attempts to add write permission and then retries.
    If the error is for another reason it re-raises the error.
    """
    # Is the error an access error?
    os.chmod(path, stat.S_IWRITE)
    os.unlink(path)

def cleanup_repo(path: str):
    """
    Removes the temporary directory.
    """
    if os.path.exists(path):
        shutil.rmtree(path, onerror=on_rm_error)
