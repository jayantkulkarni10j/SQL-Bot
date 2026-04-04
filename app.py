import streamlit as st
import requests
import json

API_URL = "http://localhost:8000/chat"

st.set_page_config(page_title="Supply Chain Copilot", page_icon="📦", layout="wide")
st.title("📦 Supply Chain AI Copilot")
st.write("Ask questions about your suppliers, warehouses, inventory, and shipments in natural language!")

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display chat messages from history on app rerun
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# React to user input
if prompt := st.chat_input("E.g., How many active orders do we have?"):
    st.chat_message("user").markdown(prompt)
    st.session_state.messages.append({"role": "user", "content": prompt})

    with st.chat_message("assistant"):
        # We will use st.status to hold the intermediate thoughts!
        status_box = st.status("Agent Workflow Starting...", expanded=True)
        final_answer_placeholder = st.empty()
        
        sql_query = None
        final_answer = None
        
        try:
            # stream=True ensures we wait for JSON chunks as they exit the generator
            response = requests.post(API_URL, json={"question": prompt}, stream=True)
            response.raise_for_status()
            
            # iter_lines() yields each line as soon as it's received
            for line in response.iter_lines():
                if line:
                    data = json.loads(line)
                    
                    if "fatal_error" in data:
                        status_box.update(label="Workflow Failed", state="error", expanded=True)
                        st.error(f"Backend Error: {data['fatal_error']}")
                        break
                        
                    # data looks like: {"node_name": {"key_updated": "val"}}
                    for node_name, state_update in data.items():
                        status_box.write(f"✅ **{node_name.replace('_', ' ').title()}** agent completed.")
                        
                        # Pluck the generated SQL if this node updated it
                        if "sql_query" in state_update and state_update["sql_query"]:
                            sql_query = state_update["sql_query"]
                            
                        # If a node encountered a SQL error and is retrying
                        if state_update.get("sql_error"):
                            status_box.write(f"⚠️ SQL execution failed. Self-correcting: `{state_update['sql_error']}`")
                            
                        # Pluck the final answer if this node updated it
                        if "final_answer" in state_update and state_update["final_answer"]:
                            final_answer = state_update["final_answer"]
                            final_answer_placeholder.markdown(final_answer)

            # Collapse the status box now that workflow is done
            status_box.update(label="Workflow Completed", state="complete", expanded=False)
            
            if sql_query:
                with st.expander("View Generated SQL"):
                    st.code(sql_query, language="sql")
                    
            if final_answer:
                st.session_state.messages.append({"role": "assistant", "content": final_answer})
                
        except requests.exceptions.RequestException as e:
            status_box.update(label="Connection Error", state="error")
            st.error(f"Error connecting to the backend API: {e}. Ensure 'uvicorn api:app' is running.")
