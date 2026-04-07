import json
from openai import OpenAI
import os
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(
    api_key=os.getenv("DATABRICKS_TOKEN"),
    base_url=f"https://{os.getenv('DATABRICKS_HOST')}/serving-endpoints"
)

MODEL_ENDPOINT = os.getenv("MODEL_NAME")


class DatabricksSQLAgent:

    def __init__(self, metadata: dict):
        self.metadata = metadata

    def _prompt(self):
        return f"""
            You are a Databricks SQL Expert.

            ### AVAILABLE TABLES (USE EXACTLY AS GIVEN):
            {json.dumps(self.metadata, indent=2)}

            ### STRICT RULES:
            1. Use ONLY the tables provided above.
            2. ALWAYS use FULL table names like:
            `catalog`.`schema`.`table`
            3. DO NOT invent table names.
            4. DO NOT modify table names.
            5. DO NOT guess columns.
            6. If not possible, return: INSUFFICIENT METADATA

            ### OUTPUT:
            Return ONLY SQL query.
            """

    def generate_sql(self, kpi: str):
        response = client.chat.completions.create(
            model=MODEL_ENDPOINT,
            messages=[
                {"role": "system", "content": self._prompt()},
                {"role": "user", "content": kpi}
            ],
            temperature=0
        )

        sql = response.choices[0].message.content.strip()

        if "```" in sql:
            sql = sql.split("```")[1].replace("sql", "").strip()

        return sql