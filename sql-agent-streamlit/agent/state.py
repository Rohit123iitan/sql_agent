from typing import TypedDict, Any, List, Dict

class AgentState(TypedDict, total=False):
    user_query: str
    parsed_query: str
    schema: Dict[str, Any]
    selected_tables: List[str]
    generated_sql: str
    execution_result: Any
    final_response: str
    error: str
    retries: int
    agent_trace: List[Dict[str, str]]