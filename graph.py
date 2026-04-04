from langgraph.graph import StateGraph, START, END
from state.graph_state import GraphState

from agents.query_understanding_agent import query_understanding_node
from agents.schema_retrieval_agent import schema_retrieval_node
from agents.sql_generation_agent import sql_generation_node
from agents.sql_validation_agent import sql_validation_node
from agents.sql_execution_agent import sql_execution_node
from agents.response_formatter_agent import response_formatter_node

MAX_RETRIES = 3

def route_after_execution(state: GraphState) -> str:
    """
    Decides whether to retry SQL generation or move to formatting.
    """
    if state.get("sql_error"):
        if state.get("retry_count", 0) < MAX_RETRIES:
            return "sql_generation"
    return "response_formatter"

def build_graph():
    workflow = StateGraph(GraphState)
    
    # Add nodes (Agents)
    workflow.add_node("query_understanding", query_understanding_node)
    workflow.add_node("schema_retrieval", schema_retrieval_node)
    workflow.add_node("sql_generation", sql_generation_node)
    workflow.add_node("sql_validation", sql_validation_node)
    workflow.add_node("sql_execution", sql_execution_node)
    workflow.add_node("response_formatter", response_formatter_node)
    
    # Add edges
    workflow.add_edge(START, "query_understanding")
    workflow.add_edge("query_understanding", "schema_retrieval")
    workflow.add_edge("schema_retrieval", "sql_generation")
    workflow.add_edge("sql_generation", "sql_validation")
    workflow.add_edge("sql_validation", "sql_execution")
    
    # Conditional edge after execution for retry logic
    workflow.add_conditional_edges(
        "sql_execution",
        route_after_execution,
        {
            "sql_generation": "sql_generation",
            "response_formatter": "response_formatter"
        }
    )
    
    workflow.add_edge("response_formatter", END)
    
    # Compile Graph
    app = workflow.compile()
    return app
