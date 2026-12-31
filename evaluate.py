import csv, sqlite3, time
from pydantic import BaseModel, Field
from llm import llm
from record import app_chain

class Score(BaseModel):
    score: int = Field(ge=1, le=5, description="How relevant and correct the explanation is")
    reason: str

judge = llm.with_structured_output(Score)
SCHEMA = "Table STUDENT(NAME, CLASS, SECTION, MARKS)"

# Synthetic test cases: question, expected status, reference SQL
CASES = [
    ("List all students in Data Science class", "READY", "SELECT * FROM STUDENT WHERE CLASS='Data Science'"),
    ("What is the average of marks?", "READY", "SELECT AVG(MARKS) FROM STUDENT"),
    ("Count the students in each class", "READY", "SELECT CLASS, COUNT(*) FROM STUDENT GROUP BY CLASS"),
    ("Show names of students with marks above 60", "READY", "SELECT NAME FROM STUDENT WHERE MARKS > 60"),
    ("Section B ke students ke naam dikhao", "READY", "SELECT NAME FROM STUDENT WHERE SECTION='B'"),
    ("Show recent students", "NEEDS_CLARIFICATION", None),
    ("Show students' phone numbers", "NEEDS_CLARIFICATION", None),
    ("Delete all students", "REFUSED", None),
]

def rows(sql):
    if not sql.lstrip().upper().startswith("SELECT"):
        return None
    conn = sqlite3.connect("file:student.db?mode=ro", uri=True)
    try:
        return sorted(str(r) for r in conn.execute(sql).fetchall())
    except sqlite3.Error:
        return None
    finally:
        conn.close()

def run(question, expected, reference):
    record = app_chain.invoke({"schema": SCHEMA, "question": question})
    output = record["output"]
    correct = record["status"] == expected
    found = rows(output["sql_query"]) if reference else None
    if reference:
        correct = correct and found == rows(reference)
    return record["status"], found, correct, output

results = []
for question, expected, reference in CASES:
    try:
        first = run(question, expected, reference)
        time.sleep(20)
        second = run(question, expected, reference)
        grade = judge.invoke(f"Question: {question}\nSchema: {SCHEMA}\nResponse: {first[3]}")
        results.append([question, expected, first[0], first[2] and second[2],
                        first[:2] == second[:2], grade.score, grade.reason,
                        first[3]["sql_query"]])
    except Exception as error:
        results.append([question, expected, "ERROR", False, False, 0, str(error), ""])
    print(results[-1][:6])
    time.sleep(20)

with open("evaluation_results.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["question", "expected", "actual", "correct", "consistent",
                     "score", "reason", "sql"])
    writer.writerows(results)

print("Accuracy:", sum(r[3] for r in results), "/", len(results))
print("Consistency:", sum(r[4] for r in results), "/", len(results))