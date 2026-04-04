# LangGraph Text-to-SQL Supply Chain Chatbot

This repository contains a full Multi-Agent Langgraph framework designed to transform natural language into SQL Server queries. It uses a Vector Database to securely and privately map intents without sharing your entire schema context!

## Prerequisites

1. Python 3.11+
2. A running SQL Server Instance. You will need to manually create a database first if it doesn't exist (e.g. `CREATE DATABASE SupplyChain`). The setup script only drops/creates specific tables *inside* the DB you configure.
3. Your Google Gemini API Key.

---

## Steps to Run the Application

### 1. Configure the Environment
- Copy or navigate to the `.env` file in the root directory.
- Update `GOOGLE_API_KEY` to your Gemini API Key.
- Update `SQL_SERVER_CONNECTION_STRING` with your SQLAlchemy string mimicking standard PyODBC connection (e.g., `mssql+pyodbc://USER:PASS@SERVER/SupplyChain?driver=ODBC+Driver+17+for+SQL+Server`).

### 2. Install Packages
```bash
pip install -r requirements.txt
```

### 3. Setup Your Database (Dummy Data)
If you want to use the included test set of Supply Chain Dummy data, run the setup script. This script will build 10 interconnected tables like Suppliers, Products, and Shipments directly into your SQL Server and insert 40 rows of placeholder data.
```bash
python setup_database.py
```
> **Warning**: Keep in mind that `setup_database.py` drops and deletes these specific tables before recreating them! Do not use this over your production database table names.

### 4. Setup Your Chroma Vector Store
To avoid flooding the Gemini Context window with irrelevant tables on every request, we store the CSV schema locally. Initialize the DB:
```bash
python setup_vector_db.py
```
> Wait until you see `Ingestion complete. Chroma DB is ready.`

### 5. Chat with your Database!
Start the Langgraph multi-agent workflow CLI:
```bash
python main.py
```
You will enter a chatbot loop where you can ask questions like:
- *"Who are the suppliers located in Pune?"*
- *"Count total inventory quantity per warehouse"*
- *"Which products have a category of Electronics?"*

The system will stream its inner thoughts out loud to the terminal so you can witness the process of understanding your intent, isolating tables, and generating verified `T-SQL`.

Enjoy your new text-to-SQL architecture!
