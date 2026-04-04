import pandas as pd
from langchain_core.documents import Document
from tools.vector_db_tools import get_vectorstore
import os

def ingest_csv_to_chroma(csv_path: str):
    print(f"Reading CSV from {csv_path}...")
    df = pd.read_csv(csv_path, sep='|')
    
    docs = []
    
    # We create a document for each table combining its columns
    for table_name, group in df.groupby('table_name'):
        content = f"Table: {table_name}\n"
        content += "Columns:\n"
        for _, row in group.iterrows():
            content += f" - {row['column_name']} ({row['data_type']}): {row['description']}\n"
            if str(row['is_primary_key']).lower() == 'yes':
                content += "   -> Primary Key\n"
            if str(row['is_foreign_key']).lower() == 'yes':
                content += f"   -> Foreign Key referencing {row['reference_table']}\n"
        
        doc = Document(page_content=content, metadata={"table_name": table_name})
        docs.append(doc)
    
    print(f"Created {len(docs)} documents. Ingesting into ChromaDB...")

    vectorstore = get_vectorstore()
    vectorstore.add_documents(docs)
    print("Ingestion complete. Chroma DB is ready.")

if __name__ == "__main__":
    csv_file = "d:/SQL-Bot/supplychain_metadata.csv"
    if os.path.exists(csv_file):
        ingest_csv_to_chroma(csv_file)
    else:
        print(f"File not found: {csv_file}")
