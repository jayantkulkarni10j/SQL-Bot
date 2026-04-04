from tools.vector_db_tools import retrieve_schema_context
from state.graph_state import GraphState

def schema_retrieval_node(state: GraphState) -> dict:
    """
    Retrieves the most relevant tables for the given question and intent.
    """
    # A good search query combines the original question and the extracted intent
    search_query = f"{state['question']} {state['intent']}"
    
    # Retrieve top 4 most relevant tables
    schema_context = retrieve_schema_context(search_query, k=4)
    return {"schema_context": schema_context}
