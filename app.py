import sqlite3
import streamlit as st
from record import app_chain

st.title("Text-to-SQL Generator")
schema = st.text_area("Database schema", "Table USERS(ID, NAME, AGE, CITY)")
question = st.text_input("Question")

if st.button("Generate") and question:
    record = app_chain.invoke({"schema": schema, "question": question})
    st.json(record)
    sql = record["output"]["sql_query"]
    if record["status"] == "READY" and sql.lstrip().upper().startswith("SELECT"):
        try:
            conn = sqlite3.connect("file:users.db?mode=ro", uri=True)
            st.table(conn.execute(sql).fetchall())
            conn.close()
        except sqlite3.Error as error:
            st.error(f"Could not run the query: {error}")