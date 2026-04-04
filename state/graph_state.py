from typing import TypedDict, Optional, List, Any

class GraphState(TypedDict):
    """
    Represents the state of our Agent-to-Agent Text-to-SQL LangGraph workflow.
    """
    question: str
    intent: str
    schema_context: str
    sql_query: str
    sql_error: Optional[str]
    sql_result: Optional[List[Any]]
    retry_count: int
    final_answer: str
