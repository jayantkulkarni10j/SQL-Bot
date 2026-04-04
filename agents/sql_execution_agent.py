from tools.db_tools import execute_sql
from state.graph_state import GraphState

def sql_execution_node(state: GraphState) -> dict:
    """
    Executes the validated SQL query against the database.
    If it fails, it tracks the error and increments the retry count.
    """
    # If validation already failed, skip execution and just increment retry
    if state.get("sql_error"):
        return {
            "retry_count": state.get("retry_count", 0) + 1
        }
        
    query = state["sql_query"]
    result = execute_sql(query)
 
    
    if isinstance(result, dict) and "error" in result:
        return {
            "sql_error": result["error"],
            "retry_count": state.get("retry_count", 0) + 1,
            "sql_result": None
        }
        
    return {
        "sql_result": result,
        "sql_error": None
    }
