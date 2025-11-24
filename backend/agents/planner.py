from langgraph.graph import StateGraph, END
from backend.agents.state import AgentState
from backend.core.llm import get_llm
from langchain_core.messages import SystemMessage, HumanMessage

llm = get_llm()

def planner_node(state: AgentState):
    # Simple planner: Just decide to run all agents for now
    # In a real system, this would use LLM to decide based on user_query
    return {"plan": ["docs_analysis", "security_analysis"]}

def docs_agent_node(state: AgentState):
    # Analyze documentation
    # Use RAG to find README or docs
    # For now, mock or simple LLM call
    repo_hash = state['repo_hash']
    prompt = f"Analyze the documentation quality for repo {repo_hash}. Suggest improvements."
    # In real impl, we'd use tools here.
    
    result = "Documentation Analysis: README exists but lacks detailed setup instructions."
    return {"results": {**state.get('results', {}), "docs": result}}

def security_agent_node(state: AgentState):
    result = "Security Analysis: No hardcoded secrets found (mock)."
    return {"results": {**state.get('results', {}), "security": result}}

def report_generator_node(state: AgentState):
    results = state['results']
    report = f"""
    # AutoDocs Analysis Report
    
    ## Documentation
    {results.get('docs')}
    
    ## Security
    {results.get('security')}
    """
    return {"final_report": report}

workflow = StateGraph(AgentState)

workflow.add_node("planner", planner_node)
workflow.add_node("docs_agent", docs_agent_node)
workflow.add_node("security_agent", security_agent_node)
workflow.add_node("report_generator", report_generator_node)

workflow.set_entry_point("planner")

workflow.add_edge("planner", "docs_agent")
workflow.add_edge("docs_agent", "security_agent")
workflow.add_edge("security_agent", "report_generator")
workflow.add_edge("report_generator", END)

app = workflow.compile()
