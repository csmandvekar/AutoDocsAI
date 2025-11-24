from typing import TypedDict, List, Dict, Any, Optional

class AgentState(TypedDict):
    repo_id: str
    repo_hash: str
    user_query: Optional[str]
    plan: List[str]
    results: Dict[str, Any]
    final_report: Optional[str]
    messages: List[Any] # For chat history if needed
