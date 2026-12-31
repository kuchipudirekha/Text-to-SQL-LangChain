import sqlite3
import gradio as gr
import pandas as pd
import os
from record import app_chain
from langfuse.langchain import CallbackHandler
from guardrails import guarded_invoke
langfuse_handler = CallbackHandler()

def generate(schema, question):
    if not schema.strip() or not question.strip():
        return {"error": "Enter both a schema and a question."}, None
    record = guarded_invoke(
    {"schema": schema, "question": question},
    config={"callbacks": [langfuse_handler]})
    sql = record["output"]["sql_query"]
    rows = None
    if record["status"] == "READY" and sql.lstrip().upper().startswith("SELECT"):
        try:
            conn = sqlite3.connect("file:student.db?mode=ro", uri=True)
            cursor = conn.execute(sql)
            columns = [c[0] for c in cursor.description]
            rows = pd.DataFrame(cursor.fetchall(), columns=columns)
            conn.close()
        except sqlite3.Error as error:
            record["execution_error"] = str(error)
    return record, rows

gr.Interface(
    fn=generate,
    inputs=[gr.Textbox(label="Database schema", value="Table STUDENT(NAME, CLASS, SECTION, MARKS). CLASS is the course name; values: 'Data Science', 'Data analytics', 'Cloud', 'devops'."),
            gr.Textbox(label="Question")],
    outputs=[gr.JSON(label="Result"), gr.Dataframe(label="Rows")],
    title="Text-to-SQL Generator",
).launch(server_name="0.0.0.0", server_port=int(os.environ.get("PORT", 7860)))