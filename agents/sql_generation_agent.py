from langchain_core.prompts import PromptTemplate
from utils.llm_config import get_llm
from state.graph_state import GraphState

def sql_generation_node(state: GraphState) -> dict:
    """
    Generates a T-SQL query based on the retrieved schema and user intent.
    Handles retry logic by incorporating previous errors into the prompt.
    """
    error_context = ""
    if state.get("sql_error"):
        error_context = f"\n\nWARNING: The last generated query failed with error:\n{state['sql_error']}\nFix the query to address this error."

    prompt_str = (
        "You are an expert T-SQL developer for a SQL Server database. Your task is to write a strictly valid T-SQL query "
        "to answer the user's question, using ONLY the tables and columns provided in the Schema Context.\n\n"
        "User Question: {question}\n"
        "Analytical Intent: {intent}\n\n"
        "Schema Context:\n{schema_context}\n"
        "{error_context}\n"
        "Output ONLY the SQL query. Do not include markdown tags like ```sql. Do not explain your answer."
    )
    
    prompt = PromptTemplate.from_template(prompt_str)
    llm = get_llm()
    chain = prompt | llm
    
    response = chain.invoke({
        "question": state["question"],
        "intent": state["intent"],
        "schema_context": state["schema_context"],
        "error_context": error_context
    })

    raw_query = response.content.strip()
    return {"sql_query": raw_query}
