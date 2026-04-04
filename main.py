import os
from graph import build_graph
import warnings

# Suppress some langchain warnings for cleaner CLI
warnings.filterwarnings("ignore")

def main():
    print("Welcome to the Supply Chain Text-to-SQL Multi-Agent System!")
    
    if not os.getenv("GOOGLE_API_KEY"):
        print("WARNING: GOOGLE_API_KEY is not set in the environment.")
    if not os.getenv("SQL_SERVER_CONNECTION_STRING"):
        print("WARNING: SQL_SERVER_CONNECTION_STRING is not set in the environment.")
        
    app = build_graph()
    
    while True:
        try:
            user_input = input("\nAsk a question about your supply chain (or type 'quit' to exit):\n> ")
            if user_input.lower() in ['quit', 'exit', 'q']:
                break
                
            if not user_input.strip():
                continue
                
            # Initialize Graph State
            inputs = {
                "question": user_input,
                "retry_count": 0,
                "sql_error": None,
                "sql_query": "",
                "sql_result": None
            }
            
            print("\nThinking...")
            # Stream events to show agent progress
            for output in app.stream(inputs):
                for node_name, state_update in output.items():
                    print(f"--- [Agent: {node_name}] ---")
                    if node_name == "sql_generation":
                        print(f"Generated SQL:\n{state_update.get('sql_query', '')}")
                    if state_update.get("sql_error"):
                        print(f"Error encountered: {state_update['sql_error']}")
                    if node_name == "response_formatter":
                        print(f"\nFinal Answer:\n{state_update.get('final_answer', '')}")
                        
        except KeyboardInterrupt:
            break
        except Exception as e:
            print(f"An error occurred: {e}")

if __name__ == "__main__":
    main()
