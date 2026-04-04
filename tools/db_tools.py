from sqlalchemy import create_engine, text
from utils.config import SQL_SERVER_CONNECTION_STRING

def execute_sql(query: str):
    """
    Executes a SQL query on the SQL Server against the configured SupplyChain DB.
    Returns the result as a list of dictionaries if successful,
    or a string with the error if it fails.
    """
    if not SQL_SERVER_CONNECTION_STRING:
        return {"error": "SQL_SERVER_CONNECTION_STRING is not set in environment variables."}

    engine = create_engine(SQL_SERVER_CONNECTION_STRING)
    try:
        with engine.connect() as connection:
            result = connection.execute(text(query))
            if result.returns_rows:
                # Convert to dict for easier JSON serialization downstream
                return [dict(row._mapping) for row in result]
            else:
                connection.commit()
                return {"status": "Query executed successfully. No rows returned."}
    except Exception as e:
        return {"error": str(e)}
