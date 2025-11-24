import os
import ast
from typing import List, Dict, Any

class CodeChunk:
    def __init__(self, file_path: str, chunk_id: str, content: str, metadata: Dict[str, Any]):
        self.file_path = file_path
        self.chunk_id = chunk_id
        self.content = content
        self.metadata = metadata

def is_binary(file_path: str) -> bool:
    try:
        with open(file_path, 'tr') as check_file:
            check_file.read()
            return False
    except:
        return True

def get_language(file_path: str) -> str:
    ext = os.path.splitext(file_path)[1].lower()
    if ext == ".py": return "python"
    if ext in [".js", ".jsx"]: return "javascript"
    if ext in [".ts", ".tsx"]: return "typescript"
    if ext == ".md": return "markdown"
    return "text"

class PythonChunker:
    def chunk(self, file_path: str, content: str) -> List[CodeChunk]:
        chunks = []
        try:
            tree = ast.parse(content)
            lines = content.splitlines()
            
            for node in ast.walk(tree):
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                    start = node.lineno - 1
                    end = node.end_lineno
                    chunk_content = "\n".join(lines[start:end])
                    
                    name = node.name
                    type_ = "class" if isinstance(node, ast.ClassDef) else "function"
                    
                    chunks.append(CodeChunk(
                        file_path=file_path,
                        chunk_id=f"{type_}:{name}:{node.lineno}",
                        content=chunk_content,
                        metadata={
                            "type": type_,
                            "name": name,
                            "start_line": node.lineno,
                            "end_line": node.end_lineno
                        }
                    ))
        except Exception as e:
            # Fallback to whole file or simple splitting if parse fails
            print(f"Failed to parse {file_path}: {e}")
            pass
            
        # Also add the whole file as a context chunk if it's small, or split by tokens if large
        # For MVP, let's just ensure we have at least one chunk if AST failed or returned nothing
        if not chunks:
             chunks.append(CodeChunk(
                file_path=file_path,
                chunk_id="file:root",
                content=content,
                metadata={"type": "file"}
            ))
            
        return chunks

def parse_repo(repo_path: str) -> List[CodeChunk]:
    chunks = []
    ignore_dirs = {'.git', 'node_modules', '__pycache__', 'venv', '.env', 'dist', 'build'}
    
    for root, dirs, files in os.walk(repo_path):
        dirs[:] = [d for d in dirs if d not in ignore_dirs]
        
        for file in files:
            file_path = os.path.join(root, file)
            rel_path = os.path.relpath(file_path, repo_path)
            
            if is_binary(file_path):
                continue
                
            try:
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
                
                lang = get_language(file_path)
                
                if lang == "python":
                    chunks.extend(PythonChunker().chunk(rel_path, content))
                else:
                    # Simple chunking for others (e.g., every 100 lines or whole file)
                    # For MVP, whole file if < 500 lines, else split
                    lines = content.splitlines()
                    if len(lines) < 500:
                        chunks.append(CodeChunk(
                            file_path=rel_path,
                            chunk_id="file:root",
                            content=content,
                            metadata={"type": "file", "language": lang}
                        ))
                    else:
                        # Split into 200 line blocks
                        for i in range(0, len(lines), 200):
                            chunk_content = "\n".join(lines[i:i+200])
                            chunks.append(CodeChunk(
                                file_path=rel_path,
                                chunk_id=f"block:{i}",
                                content=chunk_content,
                                metadata={"type": "block", "language": lang, "start_line": i+1}
                            ))
            except Exception as e:
                print(f"Error processing {file_path}: {e}")
                
    return chunks
