from langchain_chroma import Chroma
from utils.llm_config import get_embeddings
import os

CHROMA_PERSIST_DIR = "./chroma_db"

def get_vectorstore():
    """
    Returns the Chroma vector store instance initialized with Gemini embeddings.
    """
    return Chroma(
        collection_name="supplychain_schema",
        embedding_function=get_embeddings(),
        persist_directory=CHROMA_PERSIST_DIR
    )

def retrieve_schema_context(query: str, k: int = 5) -> str:
    """
    Retrieves the top k most relevant schema documents (tables/columns)
    based on the user's query and returns them as a combined string.
    """
    vectorstore = get_vectorstore()
    retriever = vectorstore.as_retriever(search_kwargs={"k": k})
    docs = retriever.invoke(query)
    
    if not docs:
        return "No relevant schema found in Vector DB."
        
    context = "\n\n".join([doc.page_content for doc in docs])
    return context
