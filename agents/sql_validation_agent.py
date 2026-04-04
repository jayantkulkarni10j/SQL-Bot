import re
from state.graph_state import GraphState

def sql_validation_node(state: GraphState) -> dict:
    """
    Performs static checks on the generated SQL to prevent destructive operations.
    Also strips any residual markdown formatting.
    """
    sql = state["sql_query"]
    
    # Clean up markdown if LLM still included it
    sql = re.sub(r"^```sql\s*", "", sql, flags=re.IGNORECASE)
    sql = re.sub(r"^```\s*", "", sql)
    sql = re.sub(r"\s*```$", "", sql)
    sql = sql.strip()

    # Basic static validation for destructive keywords
    phrases_to_block = ["DROP", "DELETE", "UPDATE", "INSERT", "TRUNCATE", "ALTER", "EXEC", "EXECUTE"]
    upper_sql = sql.upper()
    
    for phrase in phrases_to_block:
        if re.search(rf"\b{phrase}\b", upper_sql):
            return {
                "sql_query": sql,
                "sql_error": f"Validation failed: Prohibited keyword '{phrase}' found in query."
            }
            
    return {"sql_query": sql, "sql_error": None}
