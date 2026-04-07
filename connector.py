from databricks import sql
import pandas as pd
import os
from dotenv import load_dotenv

load_dotenv()

DATABRICKS_HOSTNAME = os.getenv("DATABRICKS_HOST")
SQL_WAREHOUSE_ID = os.getenv("SQL_WAREHOUSE_ID")
DATABRICKS_ACCESS_TOKEN = os.getenv("DATABRICKS_TOKEN")


def get_connection():
    return sql.connect(
        server_hostname=DATABRICKS_HOSTNAME,
        http_path=SQL_WAREHOUSE_ID,
        access_token=DATABRICKS_ACCESS_TOKEN
    )


def fetch_metadata_grouped(catalog: str, schema: str):
    query = f"""
    SELECT table_name, column_name, data_type, comment
    FROM `{catalog}`.information_schema.columns
    WHERE table_schema = '{schema}'
    """

    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(query)
        rows = cursor.fetchall()

        metadata = {}

        for row in rows:
            table, col, dtype, desc = row

            full_table = f"{catalog}.{schema}.{table}"

            if full_table not in metadata:
                metadata[full_table] = []

            metadata[full_table].append({
                "column": col,
                "type": dtype,
                "description": desc
            })

    finally:
        cursor.close()
        conn.close()

    return metadata


def execute_query(query: str) -> pd.DataFrame:
    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(query)
        result = cursor.fetchall()
        columns = [col[0] for col in cursor.description]

        df = pd.DataFrame(result, columns=columns)

    finally:
        cursor.close()
        conn.close()

    return df