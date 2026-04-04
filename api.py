from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import Optional
from graph import build_graph
import warnings
import json

warnings.filterwarnings("ignore")

app = FastAPI(title="Supply Chain Text-to-SQL API")

class ChatRequest(BaseModel):
    question: str

# Initialize Graph once
graph_app = build_graph()

@app.post("/chat")
def execute_chat_stream(request: ChatRequest):
    if not request.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty.")
        
    inputs = {
        "question": request.question,
        "retry_count": 0,
        "sql_error": None,
        "sql_query": "",
        "sql_result": None,
        "final_answer": ""
    }
    
    def generate():
        try:
            # We use graph_app.stream() instead of invoke() to get steps as they finish
            for output in graph_app.stream(inputs):
                # Output resembles: {"sql_generation": {"sql_query": "SELECT * ..."}}
                # Yield JSON strings delimited by newline for the client to parse smoothly
                yield json.dumps(output) + "\n"
        except Exception as e:
            # If an unhandled exception occurs, yield an error chunk
            yield json.dumps({"fatal_error": str(e)}) + "\n"

    # application/x-ndjson tells the client this is a stream of newline-delimited JSON objects
    return StreamingResponse(generate(), media_type="application/x-ndjson")
