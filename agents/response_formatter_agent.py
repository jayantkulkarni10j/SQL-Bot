from langchain_core.prompts import PromptTemplate
from utils.llm_config import get_llm
from state.graph_state import GraphState

def response_formatter_node(state: GraphState) -> dict:
    """
    Takes the SQL result and formats it into a human-readable response.
    """
    if state.get("sql_error") and not state.get("sql_result"):
        # We exhausted retries and still have an error
        return {
            "final_answer": f"I'm sorry, I couldn't execute a valid query to answer your question. The last error was: {state['sql_error']}"
        }
        
    prompt = PromptTemplate.from_template(
        "You are a helpful Supply Chain AI assistant. Provide a natural language answer to the user's question "
        "based on the following raw data retrieved from the database.\n\n"
        "User Question: {question}\n\n"
        "Database Result:\n{sql_result}\n\n"
        "Draft a clear, concise, and professional answer."
    )
    
    llm = get_llm()
    chain = prompt | llm
    
    # We turn the result into a string representation for the LLM
    result_str = str(state.get("sql_result", []))
    
    response = chain.invoke({
        "question": state["question"],
        "sql_result": result_str
    })
    
    return {"final_answer": response.content}
