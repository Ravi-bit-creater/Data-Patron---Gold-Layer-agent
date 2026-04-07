import json
from connector import fetch_metadata_grouped, execute_query
from agent import DatabricksSQLAgent
import os

CATALOG = input("Enter the catalog name: ")
SCHEMA = input("Enter the schema name: ")


# def validate_sql(sql, metadata):
#     """
#     Check if at least one valid table name exists in SQL
#     """
#     for table in metadata.keys():
#         table_name = table.split(".")[-1]
#         if table_name in sql:
#             return True
#     return False

if __name__ == "__main__":

    print("----Fetching metadata from Databricks---")

    # STEP 1: Fetch metadata
    metadata = fetch_metadata_grouped(CATALOG, SCHEMA)

    # STEP 2: Save metadata as JSON
    folder_path = r"C://Users//Admin//Documents//Gen AI//Gold Layer agent//Meta Data"

    # Clean names (avoid spaces or special chars issues)
    safe_catalog = CATALOG.replace(" ", "_")
    safe_schema = SCHEMA.replace(" ", "_")

    # Dynamic file name
    file_name = f"{safe_catalog}_{safe_schema}.json"
    file_path = os.path.join(folder_path, file_name)

    with open(file_path, "w") as f:
        json.dump(metadata, f, indent=2)

    print(f"--- Metadata saved ---")

    # STEP 3: Load metadata (optional but good practice)
    with open(file_path, "r") as f:
        metadata_loaded = json.load(f)

    # STEP 4: Initialize Agent
    agent = DatabricksSQLAgent(metadata_loaded)

    # STEP 5: User KPI Input
    user_kpi = input("\n Enter your KPI: ")

    # STEP 6: Generate SQL
    print("\n ----Generating SQL----")
    sql_query = agent.generate_sql(user_kpi)

    print("\n ---Generated SQL:----")
    print("-" * 50)
    print(sql_query)
    print("-" * 50)

    # STEP 7: Validate SQL
    # if not validate_sql(sql_query, metadata_loaded):
    #     print(" Invalid SQL generated (table mismatch). Try refining KPI.")
    #     exit()

    # STEP 9: Execute SQL
    print("\n ---Executing query...----")

    try:
        result_df = execute_query(sql_query)

        print("\n KPI Result:")
        print(result_df.head())

    except Exception as e:
        print("\n Execution Error:")
        print(e)