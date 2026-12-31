import re
from cache import cached_invoke

def blocked(question, reason):
    return {"status": "REFUSED", "needs_human_review": True, "question": question,
            "output": {"sql_query": "", "explanation": reason,
                       "tables_used": [], "conditions_applied": []}}

def check_input(schema, question):
    if not schema.strip() or not question.strip():
        return "Enter both a schema and a question."
    if len(question) > 300 or len(schema) > 2000:
        return "The input is too long."
    if re.search(r"ignore .{0,20}instructions|system prompt", question, re.I):
        return "Possible prompt injection."

def check_sql(sql, schema):
    query = sql.strip().rstrip(";")
    if not query.upper().startswith("SELECT") or ";" in query:
        return "Only a single SELECT query is allowed."
    if re.search(r"\b(insert|update|delete|drop|alter|create|attach|pragma)\b", query, re.I):
        return "The query contains a forbidden keyword."
    for table in re.findall(r"\b(?:from|join)\s+(\w+)", query, re.I):
        if not re.search(rf"\btable\s+{table}\b", schema, re.I):
            return f"Unknown table: {table}"

def guarded_invoke(inputs, config=None):
    schema, question = inputs["schema"], inputs["question"]
    problem = check_input(schema, question)
    if problem:
        return blocked(question, problem)
    record = cached_invoke(inputs, config=config)
    if record["status"] == "READY":
        problem = check_sql(record["output"]["sql_query"], schema)
        if problem:
            return blocked(question, problem)
    return record