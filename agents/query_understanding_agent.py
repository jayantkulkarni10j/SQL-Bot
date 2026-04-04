from langchain_core.prompts import PromptTemplate
from utils.llm_config import get_llm
from state.graph_state import GraphState

def query_understanding_node(state: GraphState) -> dict:
    """
    Extracts the analytical intent from the user's question.
    """
    prompt = PromptTemplate.from_template(
        "You are an expert Data Analyst. Analyze this question and determine the user's intent. "
        "Extract any filter criteria, specific aggregations, and main subjects.\n\n"
        "Question: {question}\n\n"
        "Output ONLY the intent as a short summary string."
    )
    
    llm = get_llm()
    chain = prompt | llm
    response = chain.invoke({"question": state["question"]})
    
    return {"intent": response.content}
